
from sqlalchemy.orm import Session

from backend.app.models.enrolment import Enrolment


def get_enrolments(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    student_id: int | None = None,
    course_offering_id: int | None = None,
    enrolment_type: str | None = None,
    status: str | None = None
):
    query = db.query(Enrolment)

    if student_id is not None:
        query = query.filter(Enrolment.student_id == student_id)

    if course_offering_id is not None:
        query = query.filter(
            Enrolment.course_offering_id == course_offering_id
        )

    if enrolment_type is not None:
        query = query.filter(
            Enrolment.enrolment_type == enrolment_type
        )

    if status is not None:
        query = query.filter(Enrolment.status == status)

    return query.order_by(Enrolment.id).offset(skip).limit(limit).all()


def get_enrolment(db: Session, enrolment_id: int):
    return db.query(Enrolment).filter(
        Enrolment.id == enrolment_id
    ).first()


def create_enrolment(db: Session, enrolment_data: dict):
    enrolment = Enrolment(**enrolment_data)
    db.add(enrolment)
    db.commit()
    db.refresh(enrolment)
    return enrolment


def update_enrolment(
    db: Session,
    enrolment: Enrolment,
    update_data: dict
):
    for key, value in update_data.items():
        setattr(enrolment, key, value)

    db.commit()
    db.refresh(enrolment)
    return enrolment


def delete_enrolment(db: Session, enrolment: Enrolment):
    db.delete(enrolment)
    db.commit()
