
from datetime import time

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.schemas.time_slot import (
    TimeSlotCreate,
    TimeSlotUpdate,
    TimeSlotResponse,
    UNIVERSITY_START,
    UNIVERSITY_END
)
from backend.app.services import time_slot_service


router = APIRouter(prefix="/time-slots", tags=["Time Slots"])


def validate_effective_time_range(start_time: time, end_time: time):
    if not (
        UNIVERSITY_START <= start_time
        and end_time <= UNIVERSITY_END
    ):
        raise HTTPException(
            status_code=422,
            detail="Time must be between 08:30 and 17:30",
        )

    if end_time <= start_time:
        raise HTTPException(
            status_code=422,
            detail="End time must be after start time",
        )

    duration_minutes = (
        end_time.hour * 60 + end_time.minute
    ) - (
        start_time.hour * 60 + start_time.minute
    )

    if duration_minutes != 60:
        raise HTTPException(
            status_code=422,
            detail="Every timetable slot must have exactly 60 minutes.",
        )


@router.post(
    "/",
    response_model=TimeSlotResponse,
    status_code=status.HTTP_201_CREATED
)
def create_time_slot(
    time_slot_data: TimeSlotCreate,
    db: Session = Depends(get_db)
):
    try:
        return time_slot_service.create_time_slot(
            db,
            time_slot_data.model_dump()
        )
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="A time slot with this day and time already exists, or data violates a database constraint."
        )


@router.get("/", response_model=list[TimeSlotResponse])
def get_time_slots(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    day_of_week: int | None = Query(default=None, ge=0, le=5),
    is_active: bool | None = None,
    db: Session = Depends(get_db)
):
    return time_slot_service.get_time_slots(
        db,
        skip=skip,
        limit=limit,
        day_of_week=day_of_week,
        is_active=is_active
    )


@router.get("/{time_slot_id}", response_model=TimeSlotResponse)
def get_time_slot(
    time_slot_id: int,
    db: Session = Depends(get_db)
):
    time_slot = time_slot_service.get_time_slot(db, time_slot_id)

    if not time_slot:
        raise HTTPException(status_code=404, detail="Time slot not found")

    return time_slot


@router.patch("/{time_slot_id}", response_model=TimeSlotResponse)
def update_time_slot(
    time_slot_id: int,
    time_slot_data: TimeSlotUpdate,
    db: Session = Depends(get_db)
):
    time_slot = time_slot_service.get_time_slot(db, time_slot_id)

    if not time_slot:
        raise HTTPException(status_code=404, detail="Time slot not found")

    update_data = time_slot_data.model_dump(exclude_unset=True)

    for field in (
        "day_of_week",
        "label",
        "start_time",
        "end_time",
        "is_active",
    ):
        if field in update_data and update_data[field] is None:
            raise HTTPException(
                status_code=422,
                detail=f"{field} cannot be null.",
            )

    effective_start = update_data.get("start_time", time_slot.start_time)
    effective_end = update_data.get("end_time", time_slot.end_time)

    validate_effective_time_range(effective_start, effective_end)

    try:
        return time_slot_service.update_time_slot(
            db,
            time_slot,
            update_data
        )
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Time slot update conflicts with an existing slot or database constraint."
        )


@router.delete(
    "/{time_slot_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_time_slot(
    time_slot_id: int,
    db: Session = Depends(get_db)
):
    time_slot = time_slot_service.get_time_slot(db, time_slot_id)

    if not time_slot:
        raise HTTPException(status_code=404, detail="Time slot not found")

    try:
        time_slot_service.delete_time_slot(db, time_slot)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Time slot cannot be deleted because related records exist."
        )
