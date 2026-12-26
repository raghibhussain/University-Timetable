
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.models.academic_term import AcademicTerm
from backend.app.models.timetable import Timetable
from backend.app.schemas.timetable import (
    TimetableCreate,
    TimetableUpdate,
    TimetableResponse,
)
from backend.app.services import timetable_service as service


router = APIRouter(prefix="/timetables", tags=["Timetables"])


def validate_term(db: Session, academic_term_id: int):
    if not db.query(AcademicTerm).filter(
        AcademicTerm.id == academic_term_id
    ).first():
        raise HTTPException(status_code=404, detail="Academic term not found")


@router.post("/", response_model=TimetableResponse, status_code=201)
def create_timetable(data: TimetableCreate, db: Session = Depends(get_db)):
    validate_term(db, data.academic_term_id)

    try:
        return service.create_timetable(db, data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Timetable version already exists for this academic term or violates a database constraint",
        )


@router.get("/", response_model=list[TimetableResponse])
def list_timetables(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    academic_term_id: int | None = Query(None, gt=0),
    status: str | None = Query(
        None,
        pattern="^(Draft|Published|Archived)$",
    ),
    db: Session = Depends(get_db),
):
    query = db.query(Timetable)

    if academic_term_id is not None:
        query = query.filter(Timetable.academic_term_id == academic_term_id)

    if status is not None:
        query = query.filter(Timetable.status == status)

    return query.offset(skip).limit(limit).all()


@router.get("/{timetable_id}", response_model=TimetableResponse)
def get_timetable(timetable_id: int, db: Session = Depends(get_db)):
    record = service.get_timetable(db, timetable_id)

    if not record:
        raise HTTPException(status_code=404, detail="Timetable not found")

    return record


@router.patch("/{timetable_id}", response_model=TimetableResponse)
def update_timetable(
    timetable_id: int,
    data: TimetableUpdate,
    db: Session = Depends(get_db),
):
    record = service.get_timetable(db, timetable_id)

    if not record:
        raise HTTPException(status_code=404, detail="Timetable not found")

    updates = data.model_dump(exclude_unset=True)
    academic_term_id = updates.get(
        "academic_term_id", record.academic_term_id
    )
    version_number = updates.get("version_number", record.version_number)

    validate_term(db, academic_term_id)

    duplicate = db.query(Timetable).filter(
        Timetable.academic_term_id == academic_term_id,
        Timetable.version_number == version_number,
        Timetable.id != timetable_id,
    ).first()

    if duplicate:
        raise HTTPException(
            status_code=409,
            detail="This version number already exists for the academic term",
        )

    try:
        return service.update_timetable(db, record, data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Database constraint violation")


@router.delete("/{timetable_id}", status_code=204)
def delete_timetable(timetable_id: int, db: Session = Depends(get_db)):
    record = service.get_timetable(db, timetable_id)

    if not record:
        raise HTTPException(status_code=404, detail="Timetable not found")

    service.delete_timetable(db, record)
    return None
