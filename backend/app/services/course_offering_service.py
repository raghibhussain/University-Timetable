
from sqlalchemy.orm import Session

from backend.app.models.course_offering import CourseOffering


def get_course_offerings(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    academic_term_id: int | None = None,
    cohort_id: int | None = None,
    curriculum_course_id: int | None = None,
    is_active: bool | None = None
):
    query = db.query(CourseOffering)

    if academic_term_id is not None:
        query = query.filter(
            CourseOffering.academic_term_id == academic_term_id
        )

    if cohort_id is not None:
        query = query.filter(CourseOffering.cohort_id == cohort_id)

    if curriculum_course_id is not None:
        query = query.filter(
            CourseOffering.curriculum_course_id == curriculum_course_id
        )

    if is_active is not None:
        query = query.filter(CourseOffering.is_active == is_active)

    return query.order_by(CourseOffering.id).offset(skip).limit(limit).all()


def get_course_offering(db: Session, offering_id: int):
    return db.query(CourseOffering).filter(
        CourseOffering.id == offering_id
    ).first()


def create_course_offering(db: Session, offering_data: dict):
    offering = CourseOffering(**offering_data)
    db.add(offering)
    db.commit()
    db.refresh(offering)
    return offering


def update_course_offering(
    db: Session,
    offering: CourseOffering,
    update_data: dict
):
    for key, value in update_data.items():
        setattr(offering, key, value)

    db.commit()
    db.refresh(offering)
    return offering


def delete_course_offering(db: Session, offering: CourseOffering):
    db.delete(offering)
    db.commit()
