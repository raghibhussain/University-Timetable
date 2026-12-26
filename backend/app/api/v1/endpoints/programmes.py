from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.models.department import Department
from backend.app.schemas.programme import (
    ProgrammeCreate,
    ProgrammeUpdate,
    ProgrammeResponse
)
from backend.app.services import programme_service


router = APIRouter(
    prefix="/programmes",
    tags=["Programmes"]
)


@router.post(
    "/",
    response_model=ProgrammeResponse,
    status_code=status.HTTP_201_CREATED
)
def create_programme(
    programme_data: ProgrammeCreate,
    db: Session = Depends(get_db)
):
    department = db.query(Department).filter(
        Department.id == programme_data.department_id
    ).first()

    if department is None:
        raise HTTPException(status_code=404, detail="Department not found.")

    try:
        return programme_service.create_programme(db, programme_data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Programme code already exists or a database constraint was violated."
        )


@router.get("/", response_model=list[ProgrammeResponse])
def read_programmes(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    department_id: int | None = Query(default=None, ge=1),
    db: Session = Depends(get_db)
):
    return programme_service.get_programmes(
        db, skip, limit, department_id
    )


@router.get("/{programme_id}", response_model=ProgrammeResponse)
def read_programme(
    programme_id: int,
    db: Session = Depends(get_db)
):
    programme = programme_service.get_programme(db, programme_id)

    if programme is None:
        raise HTTPException(status_code=404, detail="Programme not found.")

    return programme


@router.patch("/{programme_id}", response_model=ProgrammeResponse)
def update_programme(
    programme_id: int,
    programme_data: ProgrammeUpdate,
    db: Session = Depends(get_db)
):
    programme = programme_service.get_programme(db, programme_id)

    if programme is None:
        raise HTTPException(status_code=404, detail="Programme not found.")

    update_data = programme_data.model_dump(exclude_unset=True)

    for field in (
        "department_id",
        "name",
        "code",
        "degree_level",
        "duration_semesters",
        "is_active"
    ):
        if field in update_data and update_data[field] is None:
            raise HTTPException(
                status_code=422,
                detail=f"{field} cannot be null."
            )

    if "department_id" in update_data:
        department = db.query(Department).filter(
            Department.id == update_data["department_id"]
        ).first()

        if department is None:
            raise HTTPException(status_code=404, detail="Department not found.")

    try:
        return programme_service.update_programme(
            db, programme, programme_data
        )
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Programme code already exists or a database constraint was violated."
        )


@router.delete(
    "/{programme_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_programme(
    programme_id: int,
    db: Session = Depends(get_db)
):
    programme = programme_service.get_programme(db, programme_id)

    if programme is None:
        raise HTTPException(status_code=404, detail="Programme not found.")

    if programme.cohorts or programme.semesters:
        raise HTTPException(
            status_code=409,
            detail="Cannot delete programme because cohorts or semesters are linked to it."
        )

    programme_service.delete_programme(db, programme)

    return None