from collections import defaultdict

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from backend.app.models.academic_term import AcademicTerm
from backend.app.models.cohort import Cohort
from backend.app.models.course import Course
from backend.app.models.course_offering import CourseOffering
from backend.app.models.curriculum_course import CurriculumCourse
from backend.app.models.department import Department
from backend.app.models.enrolment import Enrolment
from backend.app.models.faculty import Faculty
from backend.app.models.programme import Programme
from backend.app.models.room import Room
from backend.app.models.scheduled_session import ScheduledSession
from backend.app.models.student import Student
from backend.app.models.student_term_registration import StudentTermRegistration
from backend.app.models.teacher import Teacher
from backend.app.models.teacher_leave import TeacherLeave
from backend.app.models.teacher_preference import TeacherPreference
from backend.app.models.teaching_assignment import TeachingAssignment
from backend.app.models.time_slot import TimeSlot
from backend.app.models.timetable import Timetable
from backend.app.models.user_account import UserAccount


# ---------------------------------------------------------------- timetables

def list_timetables_for_user(db: Session, user: UserAccount) -> list[dict]:
    query = db.query(Timetable)

    if user.role != "Admin":
        query = query.filter(Timetable.status == "Published")

    timetables = query.order_by(Timetable.id.desc()).all()
    terms = {
        term.id: term
        for term in db.query(AcademicTerm)
        .filter(AcademicTerm.id.in_([t.academic_term_id for t in timetables] or [0]))
        .all()
    }

    result = []
    for timetable in timetables:
        term = terms.get(timetable.academic_term_id)
        result.append(
            {
                "id": timetable.id,
                "name": timetable.name,
                "version_number": timetable.version_number,
                "status": timetable.status,
                "academic_term_id": timetable.academic_term_id,
                "term_name": term.name if term else None,
                "term_code": term.code if term else None,
            }
        )

    return result


def _resolve_timetable(
    db: Session, user: UserAccount, timetable_id: int | None
) -> Timetable | None:
    query = db.query(Timetable)

    if user.role != "Admin":
        query = query.filter(Timetable.status == "Published")

    if timetable_id is not None:
        timetable = query.filter(Timetable.id == timetable_id).first()

        if timetable is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Timetable not found",
            )

        return timetable

    return query.order_by(Timetable.id.desc()).first()


def get_my_timetable(
    db: Session, user: UserAccount, timetable_id: int | None = None
) -> dict:
    timetable = _resolve_timetable(db, user, timetable_id)

    if timetable is None:
        return {"timetable": None, "sessions": []}

    term = db.get(AcademicTerm, timetable.academic_term_id)

    options = {
        "timetable": {
            "id": timetable.id,
            "name": timetable.name,
            "version_number": timetable.version_number,
            "status": timetable.status,
            "academic_term_id": timetable.academic_term_id,
            "term_name": term.name if term else None,
            "term_code": term.code if term else None,
        }
    }

    session_query = db.query(ScheduledSession).filter(
        ScheduledSession.timetable_id == timetable.id
    )

    if user.role == "Teacher":
        offering_ids = [
            row[0]
            for row in db.query(TeachingAssignment.course_offering_id)
            .filter(
                TeachingAssignment.teacher_id == user.teacher_id,
                TeachingAssignment.is_active.is_(True),
            )
            .all()
        ]

        if not offering_ids:
            return {**options, "sessions": []}

        session_query = session_query.filter(
            ScheduledSession.course_offering_id.in_(offering_ids)
        )

    elif user.role == "Student":
        offering_ids = [
            row[0]
            for row in db.query(Enrolment.course_offering_id)
            .filter(
                Enrolment.student_id == user.student_id,
                Enrolment.status == "Enrolled",
            )
            .all()
        ]

        if not offering_ids:
            return {**options, "sessions": []}

        session_query = session_query.filter(
            ScheduledSession.course_offering_id.in_(offering_ids)
        )

    sessions = (
        session_query.order_by(
            ScheduledSession.day_of_week,
            ScheduledSession.start_time,
        ).all()
    )

    if not sessions:
        return {**options, "sessions": []}

    offering_ids = {s.course_offering_id for s in sessions}
    offerings = {
        offering.id: offering
        for offering in db.query(CourseOffering)
        .filter(CourseOffering.id.in_(offering_ids))
        .all()
    }

    curriculum_ids = {o.curriculum_course_id for o in offerings.values()}
    curriculum = {
        cc.id: cc
        for cc in db.query(CurriculumCourse)
        .filter(CurriculumCourse.id.in_(curriculum_ids or [0]))
        .all()
    }

    course_ids = {cc.course_id for cc in curriculum.values()}
    courses = {
        course.id: course
        for course in db.query(Course).filter(Course.id.in_(course_ids or [0])).all()
    }

    cohort_ids = {o.cohort_id for o in offerings.values()}
    cohorts = {
        cohort.id: cohort
        for cohort in db.query(Cohort).filter(Cohort.id.in_(cohort_ids or [0])).all()
    }

    room_ids = {s.room_id for s in sessions if s.room_id}
    rooms = {
        room.id: room
        for room in db.query(Room).filter(Room.id.in_(room_ids or [0])).all()
    }

    assignment_ids = {s.teaching_assignment_id for s in sessions if s.teaching_assignment_id}
    assignments = {
        ta.id: ta
        for ta in db.query(TeachingAssignment)
        .filter(TeachingAssignment.id.in_(assignment_ids or [0]))
        .all()
    }

    teacher_ids = {ta.teacher_id for ta in assignments.values()}
    teachers = {
        teacher.id: teacher
        for teacher in db.query(Teacher)
        .filter(Teacher.id.in_(teacher_ids or [0]))
        .all()
    }

    # Fallback teacher per offering when a session has no explicit assignment.
    offering_teacher: dict[int, str] = {}
    for ta in (
        db.query(TeachingAssignment)
        .filter(
            TeachingAssignment.course_offering_id.in_(offering_ids),
            TeachingAssignment.is_active.is_(True),
        )
        .order_by(TeachingAssignment.id)
        .all()
    ):
        if ta.course_offering_id not in offering_teacher:
            teacher = db.get(Teacher, ta.teacher_id)
            if teacher:
                offering_teacher[ta.course_offering_id] = teacher.full_name

    items = []
    for session in sessions:
        offering = offerings.get(session.course_offering_id)
        cc = curriculum.get(offering.curriculum_course_id) if offering else None
        course = courses.get(cc.course_id) if cc else None
        cohort = cohorts.get(offering.cohort_id) if offering else None
        room = rooms.get(session.room_id) if session.room_id else None

        teacher_name = None
        if session.teaching_assignment_id and session.teaching_assignment_id in assignments:
            ta = assignments[session.teaching_assignment_id]
            teacher = teachers.get(ta.teacher_id)
            teacher_name = teacher.full_name if teacher else None
        if teacher_name is None and offering:
            teacher_name = offering_teacher.get(offering.id)

        items.append(
            {
                "id": session.id,
                "timetable_id": session.timetable_id,
                "timetable_name": timetable.name,
                "day_of_week": session.day_of_week,
                "start_time": session.start_time,
                "end_time": session.end_time,
                "session_type": session.session_type,
                "course_offering_id": session.course_offering_id,
                "course_code": course.code if course else None,
                "course_title": course.title if course else None,
                "teacher_name": teacher_name,
                "room_name": room.room_number if room else None,
                "room_building": room.building if room else None,
                "cohort_code": cohort.code if cohort else None,
            }
        )

    return {**options, "sessions": items}


# ---------------------------------------------------------------- courses

def _courses_from_offerings(db: Session, offerings: list[CourseOffering]) -> list[dict]:
    if not offerings:
        return []

    offering_ids = [o.id for o in offerings]

    curriculum = {
        cc.id: cc
        for cc in db.query(CurriculumCourse)
        .filter(
            CurriculumCourse.id.in_({o.curriculum_course_id for o in offerings})
        )
        .all()
    }

    courses = {
        course.id: course
        for course in db.query(Course)
        .filter(Course.id.in_({cc.course_id for cc in curriculum.values()} or [0]))
        .all()
    }

    cohorts = {
        cohort.id: cohort
        for cohort in db.query(Cohort)
        .filter(Cohort.id.in_({o.cohort_id for o in offerings}))
        .all()
    }

    terms = {
        term.id: term
        for term in db.query(AcademicTerm)
        .filter(AcademicTerm.id.in_({o.academic_term_id for o in offerings}))
        .all()
    }

    teacher_map: dict[int, list[str]] = defaultdict(list)
    rows = (
        db.query(TeachingAssignment, Teacher)
        .join(Teacher, Teacher.id == TeachingAssignment.teacher_id)
        .filter(
            TeachingAssignment.course_offering_id.in_(offering_ids),
            TeachingAssignment.is_active.is_(True),
        )
        .order_by(TeachingAssignment.id)
        .all()
    )
    for assignment, teacher in rows:
        teacher_map[assignment.course_offering_id].append(teacher.full_name)

    latest = (
        db.query(Timetable)
        .filter(Timetable.status == "Published")
        .order_by(Timetable.id.desc())
        .first()
    )

    session_counts: dict[int, int] = defaultdict(int)
    if latest is not None:
        count_rows = (
            db.query(ScheduledSession.course_offering_id)
            .filter(
                ScheduledSession.timetable_id == latest.id,
                ScheduledSession.course_offering_id.in_(offering_ids),
            )
            .all()
        )
        for (offering_id,) in count_rows:
            session_counts[offering_id] += 1

    result = []
    for offering in offerings:
        cc = curriculum.get(offering.curriculum_course_id)
        course = courses.get(cc.course_id) if cc else None
        cohort = cohorts.get(offering.cohort_id)
        term = terms.get(offering.academic_term_id)

        result.append(
            {
                "offering_id": offering.id,
                "course_code": course.code if course else None,
                "course_title": course.title if course else None,
                "credit_hours": float(course.credit_hours) if course else None,
                "course_type": course.course_type if course else None,
                "cohort_code": cohort.code if cohort else None,
                "term_name": term.name if term else None,
                "term_code": term.code if term else None,
                "status": None,
                "teachers": teacher_map.get(offering.id, []),
                "session_count": session_counts.get(offering.id, 0),
            }
        )

    return result


def get_my_courses(db: Session, user: UserAccount) -> list[dict]:
    if user.role == "Teacher":
        assignment_ids = [
            row[0]
            for row in db.query(TeachingAssignment.course_offering_id)
            .filter(
                TeachingAssignment.teacher_id == user.teacher_id,
                TeachingAssignment.is_active.is_(True),
            )
            .all()
        ]

        if not assignment_ids:
            return []

        offerings = (
            db.query(CourseOffering)
            .filter(CourseOffering.id.in_(assignment_ids))
            .order_by(CourseOffering.id)
            .all()
        )
        return _courses_from_offerings(db, offerings)

    if user.role == "Student":
        enrolments = (
            db.query(Enrolment)
            .filter(
                Enrolment.student_id == user.student_id,
                Enrolment.status == "Enrolled",
            )
            .order_by(Enrolment.id)
            .all()
        )

        if not enrolments:
            return []

        offering_ids = [e.course_offering_id for e in enrolments]
        offerings = (
            db.query(CourseOffering)
            .filter(CourseOffering.id.in_(offering_ids))
            .all()
        )
        status_by_offering = {e.course_offering_id: e.enrolment_type for e in enrolments}

        items = _courses_from_offerings(db, offerings)
        for item in items:
            item["status"] = status_by_offering.get(item["offering_id"])
        return items

    offerings = (
        db.query(CourseOffering)
        .filter(CourseOffering.is_active.is_(True))
        .order_by(CourseOffering.id)
        .all()
    )
    return _courses_from_offerings(db, offerings)


# ---------------------------------------------------------------- summary

def _count(query) -> int:
    return query.count()


def get_summary(db: Session, user: UserAccount) -> dict:
    if user.role == "Admin":
        return {
            "role": user.role,
            "stats": {
                "user_accounts": _count(db.query(UserAccount)),
                "teachers": _count(db.query(Teacher)),
                "students": _count(db.query(Student)),
                "courses": _count(db.query(Course)),
                "rooms": _count(db.query(Room)),
                "time_slots": _count(db.query(TimeSlot)),
                "timetables": _count(db.query(Timetable)),
                "published_timetables": _count(
                    db.query(Timetable).filter(Timetable.status == "Published")
                ),
                "sessions": _count(db.query(ScheduledSession)),
                "faculties": _count(db.query(Faculty)),
                "departments": _count(db.query(Department)),
                "programmes": _count(db.query(Programme)),
                "cohorts": _count(db.query(Cohort)),
                "preferences": _count(db.query(TeacherPreference)),
                "pending_leaves": _count(
                    db.query(TeacherLeave).filter(TeacherLeave.status == "Pending")
                ),
            },
        }

    timetable_data = get_my_timetable(db, user)
    sessions = timetable_data["sessions"]
    courses = get_my_courses(db, user)

    if user.role == "Teacher":
        preference = (
            db.query(TeacherPreference)
            .filter(TeacherPreference.teacher_id == user.teacher_id)
            .first()
        )
        pending_leaves = (
            db.query(TeacherLeave)
            .filter(
                TeacherLeave.teacher_id == user.teacher_id,
                TeacherLeave.status == "Pending",
            )
            .count()
        )
        return {
            "role": user.role,
            "stats": {
                "courses": len(courses),
                "weekly_sessions": len(sessions),
                "preference_set": 1 if preference else 0,
                "pending_leaves": pending_leaves,
            },
        }

    registrations = (
        db.query(StudentTermRegistration)
        .filter(
            StudentTermRegistration.student_id == user.student_id,
            StudentTermRegistration.status == "Registered",
        )
        .count()
    )
    return {
        "role": user.role,
        "stats": {
            "enrolled_courses": len(courses),
            "weekly_sessions": len(sessions),
            "registered_terms": registrations,
        },
    }
