from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.models.faculty import Faculty
from backend.app.schemas.department import (
    DepartmentCreate,
    DepartmentUpdate,
    DepartmentResponse
)
from backend.app.services import department_service


router = APIRouter(
    prefix="/departments",
    tags=["Departments"]
)


@router.post(
    "/",
    response_model=DepartmentResponse,
    status_code=status.HTTP_201_CREATED
)
def create_department(
    department_data: DepartmentCreate,
    db: Session = Depends(get_db)
):
    faculty = db.query(Faculty).filter(
        Faculty.id == department_data.faculty_id
    ).first()

    if faculty is None:
        raise HTTPException(status_code=404, detail="Faculty not found.")

    try:
        return department_service.create_department(db, department_data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Department code already exists or a database constraint was violated."
        )


@router.get("/", response_model=list[DepartmentResponse])
def read_departments(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    faculty_id: int | None = Query(default=None, ge=1),
    db: Session = Depends(get_db)
):
    return department_service.get_departments(
        db, skip, limit, faculty_id
    )


@router.get("/{department_id}", response_model=DepartmentResponse)
def read_department(
    department_id: int,
    db: Session = Depends(get_db)
):
    department = department_service.get_department(db, department_id)

    if department is None:
        raise HTTPException(status_code=404, detail="Department not found.")

    return department


@router.patch("/{department_id}", response_model=DepartmentResponse)
def update_department(
    department_id: int,
    department_data: DepartmentUpdate,
    db: Session = Depends(get_db)
):
    department = department_service.get_department(db, department_id)

    if department is None:
        raise HTTPException(status_code=404, detail="Department not found.")

    update_data = department_data.model_dump(exclude_unset=True)

    for field in ("faculty_id", "name", "code", "is_active"):
        if field in update_data and update_data[field] is None:
            raise HTTPException(
                status_code=422,
                detail=f"{field} cannot be null."
            )

    if "faculty_id" in update_data:
        faculty = db.query(Faculty).filter(
            Faculty.id == update_data["faculty_id"]
        ).first()

        if faculty is None:
            raise HTTPException(status_code=404, detail="Faculty not found.")

    try:
        return department_service.update_department(
            db, department, department_data
        )
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Department code already exists or a database constraint was violated."
        )


@router.delete(
    "/{department_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_department(
    department_id: int,
    db: Session = Depends(get_db)
):
    department = department_service.get_department(db, department_id)

    if department is None:
        raise HTTPException(status_code=404, detail="Department not found.")

    if department.programmes:
        raise HTTPException(
            status_code=409,
            detail="Cannot delete department because programmes are linked to it."
        )

    department_service.delete_department(db, department)

    return None