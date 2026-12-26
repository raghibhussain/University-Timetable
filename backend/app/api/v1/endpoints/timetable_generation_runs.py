
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.models.timetable import Timetable
from backend.app.models.timetable_generation import TimetableGeneration
from backend.app.schemas.timetable_generation import (
    TimetableGenerationCreate,
    TimetableGenerationUpdate,
    TimetableGenerationResponse,
)
from backend.app.services import timetable_generation_service as service


router = APIRouter(
    prefix="/timetable-generation-runs",
    tags=["Timetable Generation Runs"],
)


def validate_timetable(db: Session, timetable_id: int):
    if not db.query(Timetable).filter(
        Timetable.id == timetable_id
    ).first():
        raise HTTPException(status_code=404, detail="Timetable not found")


@router.post("/", response_model=TimetableGenerationResponse, status_code=201)
def create_generation(
    data: TimetableGenerationCreate,
    db: Session = Depends(get_db),
):
    validate_timetable(db, data.timetable_id)

    try:
        return service.create_generation(db, data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Generation run violates a database constraint",
        )


@router.get("/", response_model=list[TimetableGenerationResponse])
def list_generations(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    timetable_id: int | None = Query(None, gt=0),
    status: str | None = Query(
        None,
        pattern="^(Queued|Running|Succeeded|Failed|Infeasible|Cancelled)$",
    ),
    db: Session = Depends(get_db),
):
    query = db.query(TimetableGeneration)

    if timetable_id is not None:
        query = query.filter(
            TimetableGeneration.timetable_id == timetable_id
        )

    if status is not None:
        query = query.filter(TimetableGeneration.status == status)

    return query.offset(skip).limit(limit).all()


@router.get("/{generation_id}", response_model=TimetableGenerationResponse)
def get_generation(generation_id: int, db: Session = Depends(get_db)):
    record = service.get_generation(db, generation_id)

    if not record:
        raise HTTPException(
            status_code=404,
            detail="Timetable generation run not found",
        )

    return record


@router.patch("/{generation_id}", response_model=TimetableGenerationResponse)
def update_generation(
    generation_id: int,
    data: TimetableGenerationUpdate,
    db: Session = Depends(get_db),
):
    record = service.get_generation(db, generation_id)

    if not record:
        raise HTTPException(
            status_code=404,
            detail="Timetable generation run not found",
        )

    updates = data.model_dump(exclude_unset=True)
    timetable_id = updates.get("timetable_id", record.timetable_id)

    validate_timetable(db, timetable_id)

    duration_ms = updates.get("duration_ms", record.duration_ms)

    if duration_ms is not None and duration_ms < 0:
        raise HTTPException(status_code=422, detail="duration_ms cannot be negative")

    try:
        return service.update_generation(db, record, data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Database constraint violation")


@router.delete("/{generation_id}", status_code=204)
def delete_generation(generation_id: int, db: Session = Depends(get_db)):
    record = service.get_generation(db, generation_id)

    if not record:
        raise HTTPException(
            status_code=404,
            detail="Timetable generation run not found",
        )

    service.delete_generation(db, record)
    return None
