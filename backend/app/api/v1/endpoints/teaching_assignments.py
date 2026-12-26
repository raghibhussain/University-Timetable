
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.models.teacher import Teacher
from backend.app.models.course_offering import CourseOffering
from backend.app.schemas.teaching_assignment import (
    TeachingAssignmentCreate,
    TeachingAssignmentUpdate,
    TeachingAssignmentResponse
)
from backend.app.services import teaching_assignment_service


router = APIRouter(
    prefix="/teaching-assignments",
    tags=["Teaching Assignments"]
)


def validate_assignment_references(
    db: Session,
    teacher_id: int,
    course_offering_id: int
):
    teacher = db.query(Teacher).filter(
        Teacher.id == teacher_id
    ).first()

    if not teacher:
        raise HTTPException(status_code=404, detail="Teacher not found")

    offering = db.query(CourseOffering).filter(
        CourseOffering.id == course_offering_id
    ).first()

    if not offering:
        raise HTTPException(
            status_code=404,
            detail="Course offering not found"
        )


@router.post(
    "/",
    response_model=TeachingAssignmentResponse,
    status_code=status.HTTP_201_CREATED
)
def create_teaching_assignment(
    assignment_data: TeachingAssignmentCreate,
    db: Session = Depends(get_db)
):
    validate_assignment_references(
        db,
        assignment_data.teacher_id,
        assignment_data.course_offering_id
    )

    try:
        return teaching_assignment_service.create_teaching_assignment(
            db,
            assignment_data.model_dump()
        )
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="This teacher is already assigned to this course offering, or assignment data violates a database constraint."
        )


@router.get("/", response_model=list[TeachingAssignmentResponse])
def get_teaching_assignments(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    teacher_id: int | None = None,
    course_offering_id: int | None = None,
    role: str | None = Query(
        default=None,
        pattern="^(Lead|Co-Teacher)$"
    ),
    is_active: bool | None = None,
    db: Session = Depends(get_db)
):
    return teaching_assignment_service.get_teaching_assignments(
        db,
        skip=skip,
        limit=limit,
        teacher_id=teacher_id,
        course_offering_id=course_offering_id,
        role=role,
        is_active=is_active
    )


@router.get(
    "/{assignment_id}",
    response_model=TeachingAssignmentResponse
)
def get_teaching_assignment(
    assignment_id: int,
    db: Session = Depends(get_db)
):
    assignment = teaching_assignment_service.get_teaching_assignment(
        db,
        assignment_id
    )

    if not assignment:
        raise HTTPException(
            status_code=404,
            detail="Teaching assignment not found"
        )

    return assignment


@router.patch(
    "/{assignment_id}",
    response_model=TeachingAssignmentResponse
)
def update_teaching_assignment(
    assignment_id: int,
    assignment_data: TeachingAssignmentUpdate,
    db: Session = Depends(get_db)
):
    assignment = teaching_assignment_service.get_teaching_assignment(
        db,
        assignment_id
    )

    if not assignment:
        raise HTTPException(
            status_code=404,
            detail="Teaching assignment not found"
        )

    update_data = assignment_data.model_dump(exclude_unset=True)

    validate_assignment_references(
        db,
        update_data.get("teacher_id", assignment.teacher_id),
        update_data.get(
            "course_offering_id",
            assignment.course_offering_id
        )
    )

    try:
        return teaching_assignment_service.update_teaching_assignment(
            db,
            assignment,
            update_data
        )
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Teaching assignment update conflicts with an existing record or database constraint."
        )


@router.delete(
    "/{assignment_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_teaching_assignment(
    assignment_id: int,
    db: Session = Depends(get_db)
):
    assignment = teaching_assignment_service.get_teaching_assignment(
        db,
        assignment_id
    )

    if not assignment:
        raise HTTPException(
            status_code=404,
            detail="Teaching assignment not found"
        )

    try:
        teaching_assignment_service.delete_teaching_assignment(
            db,
            assignment
        )
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Teaching assignment cannot be deleted because scheduled sessions depend on it."
        )
