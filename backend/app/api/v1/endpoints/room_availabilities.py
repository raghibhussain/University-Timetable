
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.models.room import Room
from backend.app.models.time_slot import TimeSlot
from backend.app.models.room_availability import RoomAvailability
from backend.app.schemas.room_availability import (
    RoomAvailabilityCreate,
    RoomAvailabilityUpdate,
    RoomAvailabilityResponse,
)
from backend.app.services import room_availability_service as service


router = APIRouter(
    prefix="/room-availabilities",
    tags=["Room Availabilities"],
)


def validate_references(db: Session, room_id: int, time_slot_id: int):
    if not db.query(Room).filter(Room.id == room_id).first():
        raise HTTPException(status_code=404, detail="Room not found")

    if not db.query(TimeSlot).filter(TimeSlot.id == time_slot_id).first():
        raise HTTPException(status_code=404, detail="Time slot not found")


@router.post("/", response_model=RoomAvailabilityResponse, status_code=201)
def create_availability(
    data: RoomAvailabilityCreate,
    db: Session = Depends(get_db),
):
    validate_references(db, data.room_id, data.time_slot_id)

    try:
        return service.create_room_availability(db, data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Room availability already exists for this time slot or violates a database constraint",
        )


@router.get("/", response_model=list[RoomAvailabilityResponse])
def list_availabilities(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    room_id: int | None = Query(None, gt=0),
    time_slot_id: int | None = Query(None, gt=0),
    db: Session = Depends(get_db),
):
    query = db.query(RoomAvailability)

    if room_id is not None:
        query = query.filter(RoomAvailability.room_id == room_id)

    if time_slot_id is not None:
        query = query.filter(RoomAvailability.time_slot_id == time_slot_id)

    return query.offset(skip).limit(limit).all()


@router.get("/{availability_id}", response_model=RoomAvailabilityResponse)
def get_availability(
    availability_id: int,
    db: Session = Depends(get_db),
):
    record = service.get_room_availability(db, availability_id)

    if not record:
        raise HTTPException(status_code=404, detail="Room availability not found")

    return record


@router.patch("/{availability_id}", response_model=RoomAvailabilityResponse)
def update_availability(
    availability_id: int,
    data: RoomAvailabilityUpdate,
    db: Session = Depends(get_db),
):
    record = service.get_room_availability(db, availability_id)

    if not record:
        raise HTTPException(status_code=404, detail="Room availability not found")

    updates = data.model_dump(exclude_unset=True)

    room_id = updates.get("room_id", record.room_id)
    time_slot_id = updates.get("time_slot_id", record.time_slot_id)

    validate_references(db, room_id, time_slot_id)

    duplicate = db.query(RoomAvailability).filter(
        RoomAvailability.room_id == room_id,
        RoomAvailability.time_slot_id == time_slot_id,
        RoomAvailability.id != availability_id,
    ).first()

    if duplicate:
        raise HTTPException(
            status_code=409,
            detail="Room availability already exists for this time slot",
        )

    try:
        return service.update_room_availability(db, record, data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Database constraint violation")


@router.delete("/{availability_id}", status_code=204)
def delete_availability(
    availability_id: int,
    db: Session = Depends(get_db),
):
    record = service.get_room_availability(db, availability_id)

    if not record:
        raise HTTPException(status_code=404, detail="Room availability not found")

    service.delete_room_availability(db, record)
    return None
