
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.models.room import Room
from backend.app.models.room_maintenance import RoomMaintenance
from backend.app.schemas.room_maintenance import (
    RoomMaintenanceCreate,
    RoomMaintenanceUpdate,
    RoomMaintenanceResponse,
)
from backend.app.services import room_maintenance_service as service


router = APIRouter(
    prefix="/room-maintenances",
    tags=["Room Maintenances"],
)


def validate_room(db: Session, room_id: int):
    if not db.query(Room).filter(Room.id == room_id).first():
        raise HTTPException(status_code=404, detail="Room not found")


@router.post("/", response_model=RoomMaintenanceResponse, status_code=201)
def create_maintenance(
    data: RoomMaintenanceCreate,
    db: Session = Depends(get_db),
):
    validate_room(db, data.room_id)

    try:
        return service.create_room_maintenance(db, data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Maintenance conflicts with database constraints",
        )


@router.get("/", response_model=list[RoomMaintenanceResponse])
def list_maintenances(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    room_id: int | None = Query(None, gt=0),
    status: str | None = Query(
        None,
        pattern="^(Scheduled|In Progress|Completed|Cancelled)$",
    ),
    db: Session = Depends(get_db),
):
    query = db.query(RoomMaintenance)

    if room_id is not None:
        query = query.filter(RoomMaintenance.room_id == room_id)

    if status is not None:
        query = query.filter(RoomMaintenance.status == status)

    return query.offset(skip).limit(limit).all()


@router.get("/{maintenance_id}", response_model=RoomMaintenanceResponse)
def get_maintenance(
    maintenance_id: int,
    db: Session = Depends(get_db),
):
    record = service.get_room_maintenance(db, maintenance_id)

    if not record:
        raise HTTPException(status_code=404, detail="Room maintenance not found")

    return record


@router.patch("/{maintenance_id}", response_model=RoomMaintenanceResponse)
def update_maintenance(
    maintenance_id: int,
    data: RoomMaintenanceUpdate,
    db: Session = Depends(get_db),
):
    record = service.get_room_maintenance(db, maintenance_id)

    if not record:
        raise HTTPException(status_code=404, detail="Room maintenance not found")

    updates = data.model_dump(exclude_unset=True)

    validate_room(db, updates.get("room_id", record.room_id))

    start_datetime = updates.get("start_datetime", record.start_datetime)
    end_datetime = updates.get("end_datetime", record.end_datetime)

    if end_datetime <= start_datetime:
        raise HTTPException(
            status_code=422,
            detail="end_datetime must be later than start_datetime",
        )

    try:
        return service.update_room_maintenance(db, record, data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Database constraint violation")


@router.delete("/{maintenance_id}", status_code=204)
def delete_maintenance(
    maintenance_id: int,
    db: Session = Depends(get_db),
):
    record = service.get_room_maintenance(db, maintenance_id)

    if not record:
        raise HTTPException(status_code=404, detail="Room maintenance not found")

    service.delete_room_maintenance(db, record)
    return None
