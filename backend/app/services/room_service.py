
from sqlalchemy.orm import Session

from backend.app.models.room import Room


def get_rooms(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    building: str | None = None,
    room_type: str | None = None,
    is_active: bool | None = None
):
    query = db.query(Room)

    if building is not None:
        query = query.filter(Room.building == building)

    if room_type is not None:
        query = query.filter(Room.room_type == room_type)

    if is_active is not None:
        query = query.filter(Room.is_active == is_active)

    return query.order_by(Room.id).offset(skip).limit(limit).all()


def get_room(db: Session, room_id: int):
    return db.query(Room).filter(Room.id == room_id).first()


def create_room(db: Session, room_data: dict):
    room = Room(**room_data)
    db.add(room)
    db.commit()
    db.refresh(room)
    return room


def update_room(db: Session, room: Room, update_data: dict):
    for key, value in update_data.items():
        setattr(room, key, value)

    db.commit()
    db.refresh(room)
    return room


def delete_room(db: Session, room: Room):
    db.delete(room)
    db.commit()
