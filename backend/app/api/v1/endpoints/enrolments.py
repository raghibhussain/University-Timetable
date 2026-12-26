
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.models.student import Student
from backend.app.models.course_offering import CourseOffering
from backend.app.schemas.enrolment import (
    EnrolmentCreate,
    EnrolmentUpdate,
    EnrolmentResponse
)
from backend.app.services import enrolment_service


router = APIRouter(prefix="/enrolments", tags=["Enrolments"])


def validate_enrolment_references(
    db: Session,
    student_id: int,
    course_offering_id: int,
    enrolment_type: str
):
    student = db.query(Student).filter(
        Student.id == student_id
    ).first()

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    offering = db.query(CourseOffering).filter(
        CourseOffering.id == course_offering_id
    ).first()

    if not offering:
        raise HTTPException(
            status_code=404,
            detail="Course offering not found"
        )

    if (
        enrolment_type == "Regular"
        and student.cohort_id != offering.cohort_id
    ):
        raise HTTPException(
            status_code=422,
            detail="Regular enrolment requires the student and offering to belong to the same cohort. Use Repeat or Extra for cross-cohort enrolments."
        )


@router.post(
    "/",
    response_model=EnrolmentResponse,
    status_code=status.HTTP_201_CREATED
)
def create_enrolment(
    enrolment_data: EnrolmentCreate,
    db: Session = Depends(get_db)
):
    validate_enrolment_references(
        db,
        enrolment_data.student_id,
        enrolment_data.course_offering_id,
        enrolment_data.enrolment_type
    )

    try:
        return enrolment_service.create_enrolment(
            db,
            enrolment_data.model_dump()
        )
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="This student is already enrolled in this course offering, or enrolment data violates a database constraint."
        )


@router.get("/", response_model=list[EnrolmentResponse])
def get_enrolments(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    student_id: int | None = None,
    course_offering_id: int | None = None,
    enrolment_type: str | None = Query(
        default=None,
        pattern="^(Regular|Repeat|Extra)$"
    ),
    status: str | None = Query(
        default=None,
        pattern="^(Enrolled|Dropped|Completed)$"
    ),
    db: Session = Depends(get_db)
):
    return enrolment_service.get_enrolments(
        db,
        skip=skip,
        limit=limit,
        student_id=student_id,
        course_offering_id=course_offering_id,
        enrolment_type=enrolment_type,
        status=status
    )


@router.get("/{enrolment_id}", response_model=EnrolmentResponse)
def get_enrolment(
    enrolment_id: int,
    db: Session = Depends(get_db)
):
    enrolment = enrolment_service.get_enrolment(db, enrolment_id)

    if not enrolment:
        raise HTTPException(status_code=404, detail="Enrolment not found")

    return enrolment


@router.patch("/{enrolment_id}", response_model=EnrolmentResponse)
def update_enrolment(
    enrolment_id: int,
    enrolment_data: EnrolmentUpdate,
    db: Session = Depends(get_db)
):
    enrolment = enrolment_service.get_enrolment(db, enrolment_id)

    if not enrolment:
        raise HTTPException(status_code=404, detail="Enrolment not found")

    update_data = enrolment_data.model_dump(exclude_unset=True)

    student_id = update_data.get("student_id", enrolment.student_id)
    course_offering_id = update_data.get(
        "course_offering_id",
        enrolment.course_offering_id
    )
    enrolment_type = update_data.get(
        "enrolment_type",
        enrolment.enrolment_type
    )

    validate_enrolment_references(
        db,
        student_id,
        course_offering_id,
        enrolment_type
    )

    try:
        return enrolment_service.update_enrolment(
            db,
            enrolment,
            update_data
        )
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Enrolment update conflicts with an existing record or database constraint."
        )


@router.delete(
    "/{enrolment_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_enrolment(
    enrolment_id: int,
    db: Session = Depends(get_db)
):
    enrolment = enrolment_service.get_enrolment(db, enrolment_id)

    if not enrolment:
        raise HTTPException(status_code=404, detail="Enrolment not found")

    try:
        enrolment_service.delete_enrolment(db, enrolment)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Enrolment cannot be deleted because related records exist."
        )
