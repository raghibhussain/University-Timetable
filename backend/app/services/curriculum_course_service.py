from sqlalchemy.orm import Session

from backend.app.models.curriculum_course import CurriculumCourse
from backend.app.schemas.curriculum_course import (
    CurriculumCourseCreate,
    CurriculumCourseUpdate
)


def get_curriculum_courses(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    programme_semester_id: int | None = None,
    course_id: int | None = None
):
    query = db.query(CurriculumCourse)

    if programme_semester_id is not None:
        query = query.filter(
            CurriculumCourse.programme_semester_id == programme_semester_id
        )

    if course_id is not None:
        query = query.filter(CurriculumCourse.course_id == course_id)

    return query.offset(skip).limit(limit).all()


def get_curriculum_course(db: Session, curriculum_course_id: int):
    return (
        db.query(CurriculumCourse)
        .filter(CurriculumCourse.id == curriculum_course_id)
        .first()
    )


def create_curriculum_course(
    db: Session,
    curriculum_data: CurriculumCourseCreate
):
    curriculum_course = CurriculumCourse(**curriculum_data.model_dump())

    db.add(curriculum_course)
    db.commit()
    db.refresh(curriculum_course)

    return curriculum_course


def update_curriculum_course(
    db: Session,
    curriculum_course: CurriculumCourse,
    curriculum_data: CurriculumCourseUpdate
):
    for field, value in curriculum_data.model_dump(exclude_unset=True).items():
        setattr(curriculum_course, field, value)

    db.commit()
    db.refresh(curriculum_course)

    return curriculum_course


def delete_curriculum_course(
    db: Session,
    curriculum_course: CurriculumCourse
):
    db.delete(curriculum_course)
    db.commit()