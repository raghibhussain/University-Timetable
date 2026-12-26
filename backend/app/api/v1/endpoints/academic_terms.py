from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.schemas.academic_term import (
    AcademicTermCreate,
    AcademicTermUpdate,
    AcademicTermResponse
)
from backend.app.services import academic_term_service


router = APIRouter(
    prefix="/academic-terms",
    tags=["Academic Terms"]
)


@router.post(
    "/",
    response_model=AcademicTermResponse,
    status_code=status.HTTP_201_CREATED
)
def create_academic_term(
    term_data: AcademicTermCreate,
    db: Session = Depends(get_db)
):
    if term_data.end_date <= term_data.start_date:
        raise HTTPException(
            status_code=422,
            detail="End date must be after start date."
        )

    try:
        return academic_term_service.create_academic_term(db, term_data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Academic term code already exists or a database constraint was violated."
        )


@router.get("/", response_model=list[AcademicTermResponse])
def read_academic_terms(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db)
):
    return academic_term_service.get_academic_terms(db, skip, limit)


@router.get("/{term_id}", response_model=AcademicTermResponse)
def read_academic_term(
    term_id: int,
    db: Session = Depends(get_db)
):
    term = academic_term_service.get_academic_term(db, term_id)

    if term is None:
        raise HTTPException(status_code=404, detail="Academic term not found.")

    return term


@router.patch("/{term_id}", response_model=AcademicTermResponse)
def update_academic_term(
    term_id: int,
    term_data: AcademicTermUpdate,
    db: Session = Depends(get_db)
):
    term = academic_term_service.get_academic_term(db, term_id)

    if term is None:
        raise HTTPException(status_code=404, detail="Academic term not found.")

    update_data = term_data.model_dump(exclude_unset=True)

    required_fields = (
        "name", "code", "academic_year", "term_type",
        "start_date", "end_date", "is_active"
    )

    for field in required_fields:
        if field in update_data and update_data[field] is None:
            raise HTTPException(
                status_code=422,
                detail=f"{field} cannot be null."
            )

    new_start = update_data.get("start_date", term.start_date)
    new_end = update_data.get("end_date", term.end_date)

    if new_end <= new_start:
        raise HTTPException(
            status_code=422,
            detail="End date must be after start date."
        )

    try:
        return academic_term_service.update_academic_term(
            db, term, term_data
        )
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Academic term code already exists or a database constraint was violated."
        )


@router.delete(
    "/{term_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_academic_term(
    term_id: int,
    db: Session = Depends(get_db)
):
    term = academic_term_service.get_academic_term(db, term_id)

    if term is None:
        raise HTTPException(status_code=404, detail="Academic term not found.")

    if term.course_offerings or term.timetables or term.student_registrations:
        raise HTTPException(
            status_code=409,
            detail="Cannot delete academic term because records are linked to it."
        )

    academic_term_service.delete_academic_term(db, term)

    return None