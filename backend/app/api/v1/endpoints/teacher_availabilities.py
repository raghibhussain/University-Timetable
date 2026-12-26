
from datetime import time

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.models.teacher import Teacher
from backend.app.schemas.teacher_availability import (
    TeacherAvailabilityCreate,
    TeacherAvailabilityUpdate,
    TeacherAvailabilityResponse,
)
from backend.app.services import teacher_availability_service as service


router = APIRouter(prefix="/teacher-availabilities", tags=["Teacher Availabilities"])


def validate_teacher(db: Session, teacher_id: int):
    if not db.query(Teacher).filter(Teacher.id == teacher_id).first():
        raise HTTPException(status_code=404, detail="Teacher not found")


@router.post("/", response_model=TeacherAvailabilityResponse, status_code=201)
def create_availability(
    data: TeacherAvailabilityCreate,
    db: Session = Depends(get_db),
):
    validate_teacher(db, data.teacher_id)

    try:
        return service.create_teacher_availability(db, data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Availability conflicts with database constraints")


@router.get("/", response_model=list[TeacherAvailabilityResponse])
def list_availabilities(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    teacher_id: int | None = Query(None, gt=0),
    db: Session = Depends(get_db),
):
    query = db.query(service.TeacherAvailability)

    if teacher_id is not None:
        query = query.filter(service.TeacherAvailability.teacher_id == teacher_id)

    return query.offset(skip).limit(limit).all()


@router.get("/{availability_id}", response_model=TeacherAvailabilityResponse)
def get_availability(availability_id: int, db: Session = Depends(get_db)):
    availability = service.get_teacher_availability(db, availability_id)

    if not availability:
        raise HTTPException(status_code=404, detail="Teacher availability not found")

    return availability


@router.patch("/{availability_id}", response_model=TeacherAvailabilityResponse)
def update_availability(
    availability_id: int,
    data: TeacherAvailabilityUpdate,
    db: Session = Depends(get_db),
):
    availability = service.get_teacher_availability(db, availability_id)

    if not availability:
        raise HTTPException(status_code=404, detail="Teacher availability not found")

    updates = data.model_dump(exclude_unset=True)

    teacher_id = updates.get("teacher_id", availability.teacher_id)
    validate_teacher(db, teacher_id)

    start_time = updates.get("start_time", availability.start_time)
    end_time = updates.get("end_time", availability.end_time)

    if end_time <= start_time:
        raise HTTPException(status_code=422, detail="end_time must be later than start_time")

    if start_time < time(8, 30) or end_time > time(17, 30):
        raise HTTPException(status_code=422, detail="Time must be between 08:30 and 17:30")

    try:
        return service.update_teacher_availability(db, availability, data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Availability conflicts with database constraints")


@router.delete("/{availability_id}", status_code=204)
def delete_availability(availability_id: int, db: Session = Depends(get_db)):
    availability = service.get_teacher_availability(db, availability_id)

    if not availability:
        raise HTTPException(status_code=404, detail="Teacher availability not found")

    service.delete_teacher_availability(db, availability)
    return None
