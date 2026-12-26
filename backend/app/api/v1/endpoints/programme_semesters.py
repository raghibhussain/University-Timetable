from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.models.programme import Programme
from backend.app.schemas.programme_semester import (
    ProgrammeSemesterCreate,
    ProgrammeSemesterUpdate,
    ProgrammeSemesterResponse
)
from backend.app.services import programme_semester_service


router = APIRouter(
    prefix="/programme-semesters",
    tags=["Programme Semesters"]
)


@router.post(
    "/",
    response_model=ProgrammeSemesterResponse,
    status_code=status.HTTP_201_CREATED
)
def create_programme_semester(
    semester_data: ProgrammeSemesterCreate,
    db: Session = Depends(get_db)
):
    programme = db.query(Programme).filter(
        Programme.id == semester_data.programme_id
    ).first()

    if programme is None:
        raise HTTPException(status_code=404, detail="Programme not found.")

    try:
        return programme_semester_service.create_programme_semester(
            db, semester_data
        )
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="This semester number already exists for the programme."
        )


@router.get("/", response_model=list[ProgrammeSemesterResponse])
def read_programme_semesters(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    programme_id: int | None = Query(default=None, ge=1),
    db: Session = Depends(get_db)
):
    return programme_semester_service.get_programme_semesters(
        db, skip, limit, programme_id
    )


@router.get(
    "/{semester_id}",
    response_model=ProgrammeSemesterResponse
)
def read_programme_semester(
    semester_id: int,
    db: Session = Depends(get_db)
):
    semester = programme_semester_service.get_programme_semester(
        db, semester_id
    )

    if semester is None:
        raise HTTPException(
            status_code=404,
            detail="Programme semester not found."
        )

    return semester


@router.patch(
    "/{semester_id}",
    response_model=ProgrammeSemesterResponse
)
def update_programme_semester(
    semester_id: int,
    semester_data: ProgrammeSemesterUpdate,
    db: Session = Depends(get_db)
):
    semester = programme_semester_service.get_programme_semester(
        db, semester_id
    )

    if semester is None:
        raise HTTPException(
            status_code=404,
            detail="Programme semester not found."
        )

    update_data = semester_data.model_dump(exclude_unset=True)

    for field in ("programme_id", "semester_number"):
        if field in update_data and update_data[field] is None:
            raise HTTPException(
                status_code=422,
                detail=f"{field} cannot be null."
            )

    if "programme_id" in update_data:
        programme = db.query(Programme).filter(
            Programme.id == update_data["programme_id"]
        ).first()

        if programme is None:
            raise HTTPException(
                status_code=404,
                detail="Programme not found."
            )

    try:
        return programme_semester_service.update_programme_semester(
            db, semester, semester_data
        )
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="This semester number already exists for the programme."
        )


@router.delete(
    "/{semester_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_programme_semester(
    semester_id: int,
    db: Session = Depends(get_db)
):
    semester = programme_semester_service.get_programme_semester(
        db, semester_id
    )

    if semester is None:
        raise HTTPException(
            status_code=404,
            detail="Programme semester not found."
        )

    try:
        programme_semester_service.delete_programme_semester(db, semester)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Cannot delete this semester because related records exist."
        )

    return None