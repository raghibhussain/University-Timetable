from fastapi import APIRouter

from backend.app.api.v1.endpoints import( 
    academic_terms, 
    cohorts, 
    courses, 
    curriculum_courses, 
    enrolments, 
    faculties, 
    departments, 
    programme_semesters, 
    programmes, 
    students, 
    teachers, 
    rooms, 
    teaching_assignments,
    time_slots, 
    course_offerings, 
    student_term_registrations, 
    teacher_preferences,
    teacher_leaves,
    teacher_availabilities,
    room_availabilities,
    room_maintenances,
    cohort_term_working_days,
    timetables,
    scheduled_sessions,
    timetable_generation_runs,
    timetable_change_logs,
    user_accounts
)

api_router = APIRouter()

api_router.include_router(faculties.router)
api_router.include_router(departments.router)
api_router.include_router(programmes.router)
api_router.include_router(academic_terms.router)
api_router.include_router(cohorts.router)
api_router.include_router(programme_semesters.router)
api_router.include_router(courses.router)
api_router.include_router(curriculum_courses.router)
api_router.include_router(students.router)
api_router.include_router(teachers.router)
api_router.include_router(rooms.router)
api_router.include_router(time_slots.router)
api_router.include_router(course_offerings.router)
api_router.include_router(enrolments.router)
api_router.include_router(student_term_registrations.router)
api_router.include_router(teaching_assignments.router)
api_router.include_router(teacher_availabilities.router)
api_router.include_router(teacher_leaves.router)
api_router.include_router(teacher_preferences.router)
api_router.include_router(room_availabilities.router)
api_router.include_router(room_maintenances.router)
api_router.include_router(cohort_term_working_days.router)
api_router.include_router(timetables.router)
api_router.include_router(scheduled_sessions.router)
api_router.include_router(timetable_generation_runs.router)
api_router.include_router(timetable_change_logs.router)
api_router.include_router(user_accounts.router)