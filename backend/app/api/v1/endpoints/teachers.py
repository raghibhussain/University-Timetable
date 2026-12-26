
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.models.department import Department
from backend.app.schemas.teacher import (
    TeacherCreate,
    TeacherUpdate,
    TeacherResponse
)
from backend.app.services import teacher_service


router = APIRouter(
    prefix="/teachers",
    tags=["Teachers"]
)


@router.post(
    "/",
    response_model=TeacherResponse,
    status_code=status.HTTP_201_CREATED
)
def create_teacher(
    teacher_data: TeacherCreate,
    db: Session = Depends(get_db)
):
    if teacher_data.department_id is not None:
        department = db.query(Department).filter(
            Department.id == teacher_data.department_id
        ).first()

        if not department:
            raise HTTPException(
                status_code=404,
                detail="Department not found"
            )

    try:
        return teacher_service.create_teacher(
            db,
            teacher_data.model_dump()
        )
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Teacher employee ID or email already exists"
        )


@router.get("/", response_model=list[TeacherResponse])
def get_teachers(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    department_id: int | None = None,
    is_active: bool | None = None,
    db: Session = Depends(get_db)
):
    return teacher_service.get_teachers(
        db,
        skip=skip,
        limit=limit,
        department_id=department_id,
        is_active=is_active
    )


@router.get("/{teacher_id}", response_model=TeacherResponse)
def get_teacher(
    teacher_id: int,
    db: Session = Depends(get_db)
):
    teacher = teacher_service.get_teacher(db, teacher_id)

    if not teacher:
        raise HTTPException(
            status_code=404,
            detail="Teacher not found"
        )

    return teacher


@router.patch("/{teacher_id}", response_model=TeacherResponse)
def update_teacher(
    teacher_id: int,
    teacher_data: TeacherUpdate,
    db: Session = Depends(get_db)
):
    teacher = teacher_service.get_teacher(db, teacher_id)

    if not teacher:
        raise HTTPException(
            status_code=404,
            detail="Teacher not found"
        )

    update_data = teacher_data.model_dump(exclude_unset=True)

    if (
        "department_id" in update_data
        and update_data["department_id"] is not None
    ):
        department = db.query(Department).filter(
            Department.id == update_data["department_id"]
        ).first()

        if not department:
            raise HTTPException(
                status_code=404,
                detail="Department not found"
            )

    try:
        return teacher_service.update_teacher(
            db,
            teacher,
            update_data
        )
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Teacher employee ID or email already exists"
        )


@router.delete("/{teacher_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_teacher(
    teacher_id: int,
    db: Session = Depends(get_db)
):
    teacher = teacher_service.get_teacher(db, teacher_id)

    if not teacher:
        raise HTTPException(
            status_code=404,
            detail="Teacher not found"
        )

    try:
        teacher_service.delete_teacher(db, teacher)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail=(
                "Teacher cannot be deleted because related records exist. "
                "Remove or reassign linked records first."
            )
        )
