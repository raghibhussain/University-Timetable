from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.models.programme import Programme
from backend.app.schemas.cohort import (
    CohortCreate,
    CohortUpdate,
    CohortResponse
)
from backend.app.services import cohort_service


router = APIRouter(
    prefix="/cohorts",
    tags=["Cohorts"]
)


@router.post(
    "/",
    response_model=CohortResponse,
    status_code=status.HTTP_201_CREATED
)
def create_cohort(
    cohort_data: CohortCreate,
    db: Session = Depends(get_db)
):
    if cohort_data.expected_graduation_year < cohort_data.admission_year:
        raise HTTPException(
            status_code=422,
            detail="Expected graduation year cannot be before admission year."
        )

    programme = db.query(Programme).filter(
        Programme.id == cohort_data.programme_id
    ).first()

    if programme is None:
        raise HTTPException(status_code=404, detail="Programme not found.")

    try:
        return cohort_service.create_cohort(db, cohort_data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Cohort code or programme admission year already exists."
        )


@router.get("/", response_model=list[CohortResponse])
def read_cohorts(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    programme_id: int | None = Query(default=None, ge=1),
    db: Session = Depends(get_db)
):
    return cohort_service.get_cohorts(db, skip, limit, programme_id)


@router.get("/{cohort_id}", response_model=CohortResponse)
def read_cohort(
    cohort_id: int,
    db: Session = Depends(get_db)
):
    cohort = cohort_service.get_cohort(db, cohort_id)

    if cohort is None:
        raise HTTPException(status_code=404, detail="Cohort not found.")

    return cohort


@router.patch("/{cohort_id}", response_model=CohortResponse)
def update_cohort(
    cohort_id: int,
    cohort_data: CohortUpdate,
    db: Session = Depends(get_db)
):
    cohort = cohort_service.get_cohort(db, cohort_id)

    if cohort is None:
        raise HTTPException(status_code=404, detail="Cohort not found.")

    update_data = cohort_data.model_dump(exclude_unset=True)

    required_fields = (
        "programme_id",
        "code",
        "admission_year",
        "expected_graduation_year",
        "is_active"
    )

    for field in required_fields:
        if field in update_data and update_data[field] is None:
            raise HTTPException(
                status_code=422,
                detail=f"{field} cannot be null."
            )

    new_admission_year = update_data.get(
        "admission_year", cohort.admission_year
    )
    new_graduation_year = update_data.get(
        "expected_graduation_year", cohort.expected_graduation_year
    )

    if new_graduation_year < new_admission_year:
        raise HTTPException(
            status_code=422,
            detail="Expected graduation year cannot be before admission year."
        )

    if "programme_id" in update_data:
        programme = db.query(Programme).filter(
            Programme.id == update_data["programme_id"]
        ).first()

        if programme is None:
            raise HTTPException(status_code=404, detail="Programme not found.")

    try:
        return cohort_service.update_cohort(db, cohort, cohort_data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Cohort code or programme admission year already exists."
        )


@router.delete(
    "/{cohort_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_cohort(
    cohort_id: int,
    db: Session = Depends(get_db)
):
    cohort = cohort_service.get_cohort(db, cohort_id)

    if cohort is None:
        raise HTTPException(status_code=404, detail="Cohort not found.")

    if cohort.students or cohort.course_offerings or cohort.term_working_days:
        raise HTTPException(
            status_code=409,
            detail="Cannot delete cohort because related records exist."
        )

    cohort_service.delete_cohort(db, cohort)

    return None