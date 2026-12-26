
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.models.teacher import Teacher
from backend.app.schemas.teacher_preference import (
    TeacherPreferenceCreate,
    TeacherPreferenceUpdate,
    TeacherPreferenceResponse,
)
from backend.app.services import teacher_preference_service as service


router = APIRouter(prefix="/teacher-preferences", tags=["Teacher Preferences"])


def validate_teacher(db: Session, teacher_id: int):
    if not db.query(Teacher).filter(Teacher.id == teacher_id).first():
        raise HTTPException(status_code=404, detail="Teacher not found")


@router.post("/", response_model=TeacherPreferenceResponse, status_code=201)
def create_preference(
    data: TeacherPreferenceCreate,
    db: Session = Depends(get_db),
):
    validate_teacher(db, data.teacher_id)

    try:
        return service.create_teacher_preference(db, data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="This teacher already has a preference or the data violates a database constraint",
        )


@router.get("/", response_model=list[TeacherPreferenceResponse])
def list_preferences(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    teacher_id: int | None = Query(None, gt=0),
    db: Session = Depends(get_db),
):
    query = db.query(service.TeacherPreference)

    if teacher_id is not None:
        query = query.filter(service.TeacherPreference.teacher_id == teacher_id)

    return query.offset(skip).limit(limit).all()


@router.get("/{preference_id}", response_model=TeacherPreferenceResponse)
def get_preference(preference_id: int, db: Session = Depends(get_db)):
    preference = service.get_teacher_preference(db, preference_id)

    if not preference:
        raise HTTPException(status_code=404, detail="Teacher preference not found")

    return preference


@router.patch("/{preference_id}", response_model=TeacherPreferenceResponse)
def update_preference(
    preference_id: int,
    data: TeacherPreferenceUpdate,
    db: Session = Depends(get_db),
):
    preference = service.get_teacher_preference(db, preference_id)

    if not preference:
        raise HTTPException(status_code=404, detail="Teacher preference not found")

    updates = data.model_dump(exclude_unset=True)
    validate_teacher(db, updates.get("teacher_id", preference.teacher_id))

    try:
        return service.update_teacher_preference(db, preference, data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="This teacher already has a preference or the data violates a database constraint",
        )


@router.delete("/{preference_id}", status_code=204)
def delete_preference(preference_id: int, db: Session = Depends(get_db)):
    preference = service.get_teacher_preference(db, preference_id)

    if not preference:
        raise HTTPException(status_code=404, detail="Teacher preference not found")

    service.delete_teacher_preference(db, preference)
    return None
