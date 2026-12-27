from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.schemas.course import (
    CourseCreate,
    CourseUpdate,
    CourseResponse
)
from backend.app.services import course_service


router = APIRouter(prefix="/courses", tags=["Courses"])


@router.post("/", response_model=CourseResponse, status_code=201)
def create_course(
    course_data: CourseCreate,
    db: Session = Depends(get_db)
):
    try:
        return course_service.create_course(db, course_data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Course code already exists or a database constraint was violated."
        )


@router.get("/", response_model=list[CourseResponse])
def read_courses(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db)
):
    return course_service.get_courses(db, skip, limit)


@router.get("/{course_id}", response_model=CourseResponse)
def read_course(
    course_id: int,
    db: Session = Depends(get_db)
):
    course = course_service.get_course(db, course_id)

    if course is None:
        raise HTTPException(status_code=404, detail="Course not found.")

    return course


@router.patch("/{course_id}", response_model=CourseResponse)
def update_course(
    course_id: int,
    course_data: CourseUpdate,
    db: Session = Depends(get_db)
):
    course = course_service.get_course(db, course_id)

    if course is None:
        raise HTTPException(status_code=404, detail="Course not found.")

    update_data = course_data.model_dump(exclude_unset=True)

    for field in ( 
        "code",
        "title",
        "credit_hours",
        "theory_credit_hours",
        "practical_credit_hours",
        "course_type",
        "is_active",
    ):
        if field in update_data and update_data[field] is None:
            raise HTTPException(
                status_code=422,
                detail=f"{field} cannot be null."
            )

    try:
        return course_service.update_course(db, course, course_data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Course code already exists or a database constraint was violated."
        )


@router.delete("/{course_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_course(
    course_id: int,
    db: Session = Depends(get_db)
):
    course = course_service.get_course(db, course_id)

    if course is None:
        raise HTTPException(status_code=404, detail="Course not found.")

    if course.curriculum_courses:
        raise HTTPException(
            status_code=409,
            detail="Cannot delete course because it is linked to a curriculum."
        )

    course_service.delete_course(db, course)
    return None