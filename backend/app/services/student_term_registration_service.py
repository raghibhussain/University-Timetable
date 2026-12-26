
from sqlalchemy.orm import Session

from backend.app.models.student_term_registration import (
    StudentTermRegistration
)


def get_registrations(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    student_id: int | None = None,
    academic_term_id: int | None = None,
    programme_semester_id: int | None = None,
    status: str | None = None
):
    query = db.query(StudentTermRegistration)

    if student_id is not None:
        query = query.filter(
            StudentTermRegistration.student_id == student_id
        )

    if academic_term_id is not None:
        query = query.filter(
            StudentTermRegistration.academic_term_id == academic_term_id
        )

    if programme_semester_id is not None:
        query = query.filter(
            StudentTermRegistration.programme_semester_id
            == programme_semester_id
        )

    if status is not None:
        query = query.filter(StudentTermRegistration.status == status)

    return query.order_by(
        StudentTermRegistration.id
    ).offset(skip).limit(limit).all()


def get_registration(db: Session, registration_id: int):
    return db.query(StudentTermRegistration).filter(
        StudentTermRegistration.id == registration_id
    ).first()


def create_registration(db: Session, registration_data: dict):
    registration = StudentTermRegistration(**registration_data)
    db.add(registration)
    db.commit()
    db.refresh(registration)
    return registration


def update_registration(
    db: Session,
    registration: StudentTermRegistration,
    update_data: dict
):
    for key, value in update_data.items():
        setattr(registration, key, value)

    db.commit()
    db.refresh(registration)
    return registration


def delete_registration(
    db: Session,
    registration: StudentTermRegistration
):
    db.delete(registration)
    db.commit()
