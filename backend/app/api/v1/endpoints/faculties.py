from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.models.faculty import Faculty
from backend.app.schemas.faculty import (
    FacultyCreate,
    FacultyUpdate,
    FacultyResponse
)
from backend.app.services import faculty_service


router = APIRouter(
    prefix="/faculties",
    tags=["Faculties"]
)


@router.post(
    "/",
    response_model=FacultyResponse,
    status_code=status.HTTP_201_CREATED
)
def create_faculty(
    faculty_data: FacultyCreate,
    db: Session = Depends(get_db)
):
    try:
        return faculty_service.create_faculty(db, faculty_data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Faculty name or code already exists."
        )


@router.get("/", response_model=list[FacultyResponse])
def read_faculties(
    skip: int = 0,
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db)
):
    return faculty_service.get_faculties(db, skip, limit)


@router.get("/{faculty_id}", response_model=FacultyResponse)
def read_faculty(
    faculty_id: int,
    db: Session = Depends(get_db)
):
    faculty = faculty_service.get_faculty(db, faculty_id)

    if faculty is None:
        raise HTTPException(status_code=404, detail="Faculty not found.")

    return faculty


@router.patch("/{faculty_id}", response_model=FacultyResponse)
def update_faculty(
    faculty_id: int,
    faculty_data: FacultyUpdate,
    db: Session = Depends(get_db)
):
    faculty = faculty_service.get_faculty(db, faculty_id)

    if faculty is None:
        raise HTTPException(status_code=404, detail="Faculty not found.")

    update_data = faculty_data.model_dump(exclude_unset=True)

    if any(
        update_data.get(field) is None
        for field in ("name", "code", "is_active")
        if field in update_data
    ):
        raise HTTPException(
            status_code=422,
            detail="Name, code and is_active cannot be null."
        )

    try:
        return faculty_service.update_faculty(db, faculty, faculty_data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Faculty name or code already exists."
        )


@router.delete(
    "/{faculty_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_faculty(
    faculty_id: int,
    db: Session = Depends(get_db)
):
    faculty = faculty_service.get_faculty(db, faculty_id)

    if faculty is None:
        raise HTTPException(status_code=404, detail="Faculty not found.")

    if faculty.departments:
        raise HTTPException(
            status_code=409,
            detail="Cannot delete faculty because departments are linked to it."
        )

    faculty_service.delete_faculty(db, faculty)

    return None