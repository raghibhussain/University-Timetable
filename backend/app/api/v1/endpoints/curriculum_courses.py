from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.models.course import Course
from backend.app.models.programme_semester import ProgrammeSemester
from backend.app.schemas.curriculum_course import (
    CurriculumCourseCreate,
    CurriculumCourseUpdate,
    CurriculumCourseResponse
)
from backend.app.services import curriculum_course_service


router = APIRouter(
    prefix="/curriculum-courses",
    tags=["Curriculum Courses"]
)


def validate_category(category, elective_group):
    if category == "Core" and elective_group is not None:
        raise HTTPException(
            status_code=422,
            detail="Core courses cannot have an elective group."
        )

    if category == "Elective" and not elective_group:
        raise HTTPException(
            status_code=422,
            detail="Elective courses must have an elective group."
        )


@router.post("/", response_model=CurriculumCourseResponse, status_code=201)
def create_curriculum_course(
    curriculum_data: CurriculumCourseCreate,
    db: Session = Depends(get_db)
):
    semester = db.query(ProgrammeSemester).filter(
        ProgrammeSemester.id == curriculum_data.programme_semester_id
    ).first()

    if semester is None:
        raise HTTPException(status_code=404, detail="Programme semester not found.")

    course = db.query(Course).filter(
        Course.id == curriculum_data.course_id
    ).first()

    if course is None:
        raise HTTPException(status_code=404, detail="Course not found.")

    validate_category(
        curriculum_data.course_category,
        curriculum_data.elective_group
    )

    try:
        return curriculum_course_service.create_curriculum_course(
            db, curriculum_data
        )
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="This course is already assigned to this programme semester."
        )


@router.get("/", response_model=list[CurriculumCourseResponse])
def read_curriculum_courses(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    programme_semester_id: int | None = Query(default=None, ge=1),
    course_id: int | None = Query(default=None, ge=1),
    db: Session = Depends(get_db)
):
    return curriculum_course_service.get_curriculum_courses(
        db, skip, limit, programme_semester_id, course_id
    )


@router.get("/{curriculum_course_id}", response_model=CurriculumCourseResponse)
def read_curriculum_course(
    curriculum_course_id: int,
    db: Session = Depends(get_db)
):
    item = curriculum_course_service.get_curriculum_course(
        db, curriculum_course_id
    )

    if item is None:
        raise HTTPException(status_code=404, detail="Curriculum course not found.")

    return item


@router.patch("/{curriculum_course_id}", response_model=CurriculumCourseResponse)
def update_curriculum_course(
    curriculum_course_id: int,
    curriculum_data: CurriculumCourseUpdate,
    db: Session = Depends(get_db)
):
    item = curriculum_course_service.get_curriculum_course(
        db, curriculum_course_id
    )

    if item is None:
        raise HTTPException(status_code=404, detail="Curriculum course not found.")

    data = curriculum_data.model_dump(exclude_unset=True)

    for field in ("programme_semester_id", "course_id", "course_category"):
        if field in data and data[field] is None:
            raise HTTPException(
                status_code=422,
                detail=f"{field} cannot be null."
            )

    if "programme_semester_id" in data:
        semester = db.query(ProgrammeSemester).filter(
            ProgrammeSemester.id == data["programme_semester_id"]
        ).first()

        if semester is None:
            raise HTTPException(status_code=404, detail="Programme semester not found.")

    if "course_id" in data:
        course = db.query(Course).filter(
            Course.id == data["course_id"]
        ).first()

        if course is None:
            raise HTTPException(status_code=404, detail="Course not found.")

    new_category = data.get("course_category", item.course_category)
    new_group = data.get("elective_group", item.elective_group)

    validate_category(new_category, new_group)

    try:
        return curriculum_course_service.update_curriculum_course(
            db, item, curriculum_data
        )
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Duplicate curriculum assignment or database constraint violation."
        )


@router.delete("/{curriculum_course_id}", status_code=204)
def delete_curriculum_course(
    curriculum_course_id: int,
    db: Session = Depends(get_db)
):
    item = curriculum_course_service.get_curriculum_course(
        db, curriculum_course_id
    )

    if item is None:
        raise HTTPException(status_code=404, detail="Curriculum course not found.")

    if item.course_offerings:
        raise HTTPException(
            status_code=409,
            detail="Cannot delete curriculum course because course offerings are linked to it."
        )

    curriculum_course_service.delete_curriculum_course(db, item)
    return None