
from sqlalchemy.orm import Session

from backend.app.models.teacher_availability import TeacherAvailability
from backend.app.schemas.teacher_availability import (
    TeacherAvailabilityCreate,
    TeacherAvailabilityUpdate,
)


def get_teacher_availabilities(db: Session, skip: int = 0, limit: int = 100):
    return (
        db.query(TeacherAvailability)
        .offset(skip)
        .limit(limit)
        .all()
    )


def get_teacher_availability(db: Session, availability_id: int):
    return db.query(TeacherAvailability).filter(
        TeacherAvailability.id == availability_id
    ).first()


def create_teacher_availability(
    db: Session, availability: TeacherAvailabilityCreate
):
    db_availability = TeacherAvailability(**availability.model_dump())
    db.add(db_availability)
    db.commit()
    db.refresh(db_availability)
    return db_availability


def update_teacher_availability(
    db: Session,
    db_availability: TeacherAvailability,
    availability: TeacherAvailabilityUpdate,
):
    for key, value in availability.model_dump(exclude_unset=True).items():
        setattr(db_availability, key, value)

    db.commit()
    db.refresh(db_availability)
    return db_availability


def delete_teacher_availability(db: Session, db_availability: TeacherAvailability):
    db.delete(db_availability)
    db.commit()
