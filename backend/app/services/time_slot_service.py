
from sqlalchemy.orm import Session

from backend.app.models.time_slot import TimeSlot


def get_time_slots(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    day_of_week: int | None = None,
    is_active: bool | None = None
):
    query = db.query(TimeSlot)

    if day_of_week is not None:
        query = query.filter(TimeSlot.day_of_week == day_of_week)

    if is_active is not None:
        query = query.filter(TimeSlot.is_active == is_active)

    return (
        query.order_by(TimeSlot.day_of_week, TimeSlot.start_time)
        .offset(skip)
        .limit(limit)
        .all()
    )


def get_time_slot(db: Session, time_slot_id: int):
    return db.query(TimeSlot).filter(TimeSlot.id == time_slot_id).first()


def create_time_slot(db: Session, time_slot_data: dict):
    time_slot = TimeSlot(**time_slot_data)
    db.add(time_slot)
    db.commit()
    db.refresh(time_slot)
    return time_slot


def update_time_slot(
    db: Session,
    time_slot: TimeSlot,
    update_data: dict
):
    for key, value in update_data.items():
        setattr(time_slot, key, value)

    db.commit()
    db.refresh(time_slot)
    return time_slot


def delete_time_slot(db: Session, time_slot: TimeSlot):
    db.delete(time_slot)
    db.commit()
