
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.models.academic_term import AcademicTerm
from backend.app.models.cohort import Cohort
from backend.app.models.curriculum_course import CurriculumCourse
from backend.app.schemas.course_offering import (
    CourseOfferingCreate,
    CourseOfferingUpdate,
    CourseOfferingResponse
)
from backend.app.services import course_offering_service


router = APIRouter(prefix="/course-offerings", tags=["Course Offerings"])


def validate_offering_references(
    db: Session,
    academic_term_id: int,
    cohort_id: int,
    curriculum_course_id: int
):
    term = db.query(AcademicTerm).filter(
        AcademicTerm.id == academic_term_id
    ).first()

    if not term:
        raise HTTPException(status_code=404, detail="Academic term not found")

    cohort = db.query(Cohort).filter(
        Cohort.id == cohort_id
    ).first()

    if not cohort:
        raise HTTPException(status_code=404, detail="Cohort not found")

    curriculum_course = db.query(CurriculumCourse).filter(
        CurriculumCourse.id == curriculum_course_id
    ).first()

    if not curriculum_course:
        raise HTTPException(
            status_code=404,
            detail="Curriculum course not found"
        )

    if (
        curriculum_course.programme_semester.programme_id
        != cohort.programme_id
    ):
        raise HTTPException(
            status_code=422,
            detail="Curriculum course and cohort must belong to the same programme"
        )


@router.post(
    "/",
    response_model=CourseOfferingResponse,
    status_code=status.HTTP_201_CREATED
)
def create_course_offering(
    offering_data: CourseOfferingCreate,
    db: Session = Depends(get_db)
):
    validate_offering_references(
        db,
        offering_data.academic_term_id,
        offering_data.cohort_id,
        offering_data.curriculum_course_id
    )

    try:
        return course_offering_service.create_course_offering(
            db,
            offering_data.model_dump()
        )
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="This course offering already exists or violates a database constraint."
        )


@router.get("/", response_model=list[CourseOfferingResponse])
def get_course_offerings(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    academic_term_id: int | None = None,
    cohort_id: int | None = None,
    curriculum_course_id: int | None = None,
    is_active: bool | None = None,
    db: Session = Depends(get_db)
):
    return course_offering_service.get_course_offerings(
        db,
        skip=skip,
        limit=limit,
        academic_term_id=academic_term_id,
        cohort_id=cohort_id,
        curriculum_course_id=curriculum_course_id,
        is_active=is_active
    )


@router.get("/{offering_id}", response_model=CourseOfferingResponse)
def get_course_offering(
    offering_id: int,
    db: Session = Depends(get_db)
):
    offering = course_offering_service.get_course_offering(db, offering_id)

    if not offering:
        raise HTTPException(
            status_code=404,
            detail="Course offering not found"
        )

    return offering


@router.patch("/{offering_id}", response_model=CourseOfferingResponse)
def update_course_offering(
    offering_id: int,
    offering_data: CourseOfferingUpdate,
    db: Session = Depends(get_db)
):
    offering = course_offering_service.get_course_offering(db, offering_id)

    if not offering:
        raise HTTPException(
            status_code=404,
            detail="Course offering not found"
        )

    update_data = offering_data.model_dump(exclude_unset=True)

    academic_term_id = update_data.get(
        "academic_term_id", offering.academic_term_id
    )
    cohort_id = update_data.get("cohort_id", offering.cohort_id)
    curriculum_course_id = update_data.get(
        "curriculum_course_id", offering.curriculum_course_id
    )

    validate_offering_references(
        db,
        academic_term_id,
        cohort_id,
        curriculum_course_id
    )

    try:
        return course_offering_service.update_course_offering(
            db,
            offering,
            update_data
        )
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Course offering update conflicts with an existing record or database constraint."
        )


@router.delete(
    "/{offering_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_course_offering(
    offering_id: int,
    db: Session = Depends(get_db)
):
    offering = course_offering_service.get_course_offering(db, offering_id)

    if not offering:
        raise HTTPException(
            status_code=404,
            detail="Course offering not found"
        )

    try:
        course_offering_service.delete_course_offering(db, offering)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Course offering cannot be deleted because related records exist."
        )
