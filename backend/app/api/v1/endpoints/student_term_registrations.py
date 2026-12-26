
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.models.student import Student
from backend.app.models.academic_term import AcademicTerm
from backend.app.models.programme_semester import ProgrammeSemester
from backend.app.schemas.student_term_registration import (
    StudentTermRegistrationCreate,
    StudentTermRegistrationUpdate,
    StudentTermRegistrationResponse
)
from backend.app.services import student_term_registration_service


router = APIRouter(
    prefix="/student-term-registrations",
    tags=["Student Term Registrations"]
)


def validate_registration_references(
    db: Session,
    student_id: int,
    academic_term_id: int,
    programme_semester_id: int
):
    student = db.query(Student).filter(
        Student.id == student_id
    ).first()

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    term = db.query(AcademicTerm).filter(
        AcademicTerm.id == academic_term_id
    ).first()

    if not term:
        raise HTTPException(
            status_code=404,
            detail="Academic term not found"
        )

    semester = db.query(ProgrammeSemester).filter(
        ProgrammeSemester.id == programme_semester_id
    ).first()

    if not semester:
        raise HTTPException(
            status_code=404,
            detail="Programme semester not found"
        )

    if semester.programme_id != student.cohort.programme_id:
        raise HTTPException(
            status_code=422,
            detail="Programme semester must belong to the student's cohort programme."
        )


@router.post(
    "/",
    response_model=StudentTermRegistrationResponse,
    status_code=status.HTTP_201_CREATED
)
def create_registration(
    registration_data: StudentTermRegistrationCreate,
    db: Session = Depends(get_db)
):
    validate_registration_references(
        db,
        registration_data.student_id,
        registration_data.academic_term_id,
        registration_data.programme_semester_id
    )

    try:
        return student_term_registration_service.create_registration(
            db,
            registration_data.model_dump()
        )
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Student already has a registration for this academic term, or registration data violates a database constraint."
        )


@router.get("/", response_model=list[StudentTermRegistrationResponse])
def get_registrations(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    student_id: int | None = None,
    academic_term_id: int | None = None,
    programme_semester_id: int | None = None,
    status: str | None = Query(
        default=None,
        pattern="^(Registered|On Leave|Completed|Withdrawn)$"
    ),
    db: Session = Depends(get_db)
):
    return student_term_registration_service.get_registrations(
        db,
        skip=skip,
        limit=limit,
        student_id=student_id,
        academic_term_id=academic_term_id,
        programme_semester_id=programme_semester_id,
        status=status
    )


@router.get(
    "/{registration_id}",
    response_model=StudentTermRegistrationResponse
)
def get_registration(
    registration_id: int,
    db: Session = Depends(get_db)
):
    registration = student_term_registration_service.get_registration(
        db,
        registration_id
    )

    if not registration:
        raise HTTPException(
            status_code=404,
            detail="Student term registration not found"
        )

    return registration


@router.patch(
    "/{registration_id}",
    response_model=StudentTermRegistrationResponse
)
def update_registration(
    registration_id: int,
    registration_data: StudentTermRegistrationUpdate,
    db: Session = Depends(get_db)
):
    registration = student_term_registration_service.get_registration(
        db,
        registration_id
    )

    if not registration:
        raise HTTPException(
            status_code=404,
            detail="Student term registration not found"
        )

    update_data = registration_data.model_dump(exclude_unset=True)

    validate_registration_references(
        db,
        update_data.get("student_id", registration.student_id),
        update_data.get("academic_term_id", registration.academic_term_id),
        update_data.get(
            "programme_semester_id",
            registration.programme_semester_id
        )
    )

    try:
        return student_term_registration_service.update_registration(
            db,
            registration,
            update_data
        )
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Registration update conflicts with an existing record or database constraint."
        )


@router.delete(
    "/{registration_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_registration(
    registration_id: int,
    db: Session = Depends(get_db)
):
    registration = student_term_registration_service.get_registration(
        db,
        registration_id
    )

    if not registration:
        raise HTTPException(
            status_code=404,
            detail="Student term registration not found"
        )

    try:
        student_term_registration_service.delete_registration(
            db,
            registration
        )
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Registration cannot be deleted because related records exist."
        )
