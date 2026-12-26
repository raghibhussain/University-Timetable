from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.models.cohort import Cohort
from backend.app.schemas.student import (
    StudentCreate,
    StudentUpdate,
    StudentResponse
)
from backend.app.services import student_service


router = APIRouter(prefix="/students", tags=["Students"])


@router.post("/", response_model=StudentResponse, status_code=201)
def create_student(
    student_data: StudentCreate,
    db: Session = Depends(get_db)
):
    cohort = db.query(Cohort).filter(
        Cohort.id == student_data.cohort_id
    ).first()

    if cohort is None:
        raise HTTPException(status_code=404, detail="Cohort not found.")

    try:
        return student_service.create_student(db, student_data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Student number or email already exists, or a database constraint was violated."
        )


@router.get("/", response_model=list[StudentResponse])
def read_students(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    cohort_id: int | None = Query(default=None, ge=1),
    db: Session = Depends(get_db)
):
    return student_service.get_students(db, skip, limit, cohort_id)


@router.get("/{student_id}", response_model=StudentResponse)
def read_student(
    student_id: int,
    db: Session = Depends(get_db)
):
    student = student_service.get_student(db, student_id)

    if student is None:
        raise HTTPException(status_code=404, detail="Student not found.")

    return student


@router.patch("/{student_id}", response_model=StudentResponse)
def update_student(
    student_id: int,
    student_data: StudentUpdate,
    db: Session = Depends(get_db)
):
    student = student_service.get_student(db, student_id)

    if student is None:
        raise HTTPException(status_code=404, detail="Student not found.")

    data = student_data.model_dump(exclude_unset=True)

    for field in ("cohort_id", "student_number", "full_name", "is_active"):
        if field in data and data[field] is None:
            raise HTTPException(
                status_code=422,
                detail=f"{field} cannot be null."
            )

    if "cohort_id" in data:
        cohort = db.query(Cohort).filter(
            Cohort.id == data["cohort_id"]
        ).first()

        if cohort is None:
            raise HTTPException(status_code=404, detail="Cohort not found.")

    try:
        return student_service.update_student(db, student, student_data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Student number or email already exists, or a database constraint was violated."
        )


@router.delete("/{student_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_student(
    student_id: int,
    db: Session = Depends(get_db)
):
    student = student_service.get_student(db, student_id)

    if student is None:
        raise HTTPException(status_code=404, detail="Student not found.")

    try:
        student_service.delete_student(db, student)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Cannot delete student because related records exist."
        )

    return None