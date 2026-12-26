
from sqlalchemy.orm import Session

from backend.app.models.room_availability import RoomAvailability
from backend.app.schemas.room_availability import (
    RoomAvailabilityCreate,
    RoomAvailabilityUpdate,
)


def get_room_availabilities(db: Session, skip: int = 0, limit: int = 100):
    return db.query(RoomAvailability).offset(skip).limit(limit).all()


def get_room_availability(db: Session, availability_id: int):
    return db.query(RoomAvailability).filter(
        RoomAvailability.id == availability_id
    ).first()


def create_room_availability(db: Session, data: RoomAvailabilityCreate):
    record = RoomAvailability(**data.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def update_room_availability(
    db: Session,
    record: RoomAvailability,
    data: RoomAvailabilityUpdate,
):
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(record, key, value)

    db.commit()
    db.refresh(record)
    return record


def delete_room_availability(db: Session, record: RoomAvailability):
    db.delete(record)
    db.commit()
