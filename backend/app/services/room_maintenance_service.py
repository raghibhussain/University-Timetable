
from sqlalchemy.orm import Session

from backend.app.models.room_maintenance import RoomMaintenance
from backend.app.schemas.room_maintenance import (
    RoomMaintenanceCreate,
    RoomMaintenanceUpdate,
)


def get_room_maintenances(db: Session, skip: int = 0, limit: int = 100):
    return db.query(RoomMaintenance).offset(skip).limit(limit).all()


def get_room_maintenance(db: Session, maintenance_id: int):
    return db.query(RoomMaintenance).filter(
        RoomMaintenance.id == maintenance_id
    ).first()


def create_room_maintenance(db: Session, data: RoomMaintenanceCreate):
    record = RoomMaintenance(**data.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def update_room_maintenance(
    db: Session,
    record: RoomMaintenance,
    data: RoomMaintenanceUpdate,
):
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(record, key, value)

    db.commit()
    db.refresh(record)
    return record


def delete_room_maintenance(db: Session, record: RoomMaintenance):
    db.delete(record)
    db.commit()
