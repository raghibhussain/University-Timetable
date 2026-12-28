
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.models.cohort import Cohort
from backend.app.models.academic_term import AcademicTerm
from backend.app.models.cohort_term_working_day import CohortTermWorkingDay
from backend.app.schemas.cohort_term_working_day import (
    CohortTermWorkingDayCreate,
    CohortTermWorkingDayUpdate,
    CohortTermWorkingDayResponse,
)
from backend.app.services import cohort_term_working_day_service as service

from backend.app.models.scheduled_session import ScheduledSession
from backend.app.models.course_offering import CourseOffering


router = APIRouter(
    prefix="/cohort-term-working-days",
    tags=["Cohort Term Working Days"],
)


def validate_references(db: Session, cohort_id: int, academic_term_id: int):
    if not db.query(Cohort).filter(Cohort.id == cohort_id).first():
        raise HTTPException(status_code=404, detail="Cohort not found")

    if not db.query(AcademicTerm).filter(
        AcademicTerm.id == academic_term_id
    ).first():
        raise HTTPException(status_code=404, detail="Academic term not found")


@router.post("/", response_model=CohortTermWorkingDayResponse, status_code=201)
def create_working_day(
    data: CohortTermWorkingDayCreate,
    db: Session = Depends(get_db),
):
    validate_references(db, data.cohort_id, data.academic_term_id)

    try:
        return service.create_cohort_term_working_day(db, data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Working day already exists for this cohort, term and day",
        )


@router.get("/", response_model=list[CohortTermWorkingDayResponse])
def list_working_days(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    cohort_id: int | None = Query(None, gt=0),
    academic_term_id: int | None = Query(None, gt=0),
    db: Session = Depends(get_db),
):
    query = db.query(CohortTermWorkingDay)

    if cohort_id is not None:
        query = query.filter(CohortTermWorkingDay.cohort_id == cohort_id)

    if academic_term_id is not None:
        query = query.filter(
            CohortTermWorkingDay.academic_term_id == academic_term_id
        )

    return query.order_by(
        CohortTermWorkingDay.cohort_id,
        CohortTermWorkingDay.academic_term_id,
        CohortTermWorkingDay.day_of_week,
        CohortTermWorkingDay.id,
    ).offset(skip).limit(limit).all()


@router.get("/{working_day_id}", response_model=CohortTermWorkingDayResponse)
def get_working_day(
    working_day_id: int,
    db: Session = Depends(get_db),
):
    record = service.get_cohort_term_working_day(db, working_day_id)

    if not record:
        raise HTTPException(
            status_code=404,
            detail="Cohort term working day not found",
        )

    return record


@router.patch("/{working_day_id}", response_model=CohortTermWorkingDayResponse)
def update_working_day(
    working_day_id: int,
    data: CohortTermWorkingDayUpdate,
    db: Session = Depends(get_db),
):
    record = service.get_cohort_term_working_day(db, working_day_id)

    for field, value in updates.items():
        if value is None:
            raise HTTPException(
                status_code=422,
                detail=f"{field} cannot be null",
            )

    if not record:
        raise HTTPException(
            status_code=404,
            detail="Cohort term working day not found",
        )

    updates = data.model_dump(exclude_unset=True)

    cohort_id = updates.get("cohort_id", record.cohort_id)
    academic_term_id = updates.get(
        "academic_term_id",
        record.academic_term_id,
    )
    day_of_week = updates.get("day_of_week", record.day_of_week)

    validate_references(db, cohort_id, academic_term_id)

    duplicate = db.query(CohortTermWorkingDay).filter(
        CohortTermWorkingDay.cohort_id == cohort_id,
        CohortTermWorkingDay.academic_term_id == academic_term_id,
        CohortTermWorkingDay.day_of_week == day_of_week,
        CohortTermWorkingDay.id != working_day_id,
    ).first()

    if duplicate:
        raise HTTPException(
            status_code=409,
            detail="This working day already exists for the cohort and term",
        )

    try:
        return service.update_cohort_term_working_day(db, record, data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Database constraint violation")


@router.delete("/{working_day_id}", status_code=204)
def delete_working_day(
    working_day_id: int,
    db: Session = Depends(get_db),
):
    record = service.get_cohort_term_working_day(db, working_day_id)

    if not record:
        raise HTTPException(
            status_code=404,
            detail="Cohort term working day not found",
        )

    scheduled_session = (
        db.query(ScheduledSession.id)
        .join(
            CourseOffering,
            ScheduledSession.course_offering_id == CourseOffering.id,
        )
        .filter(
            CourseOffering.cohort_id == record.cohort_id,
            CourseOffering.academic_term_id == record.academic_term_id,
            ScheduledSession.day_of_week == record.day_of_week,
        )
        .first()
    )

    if scheduled_session:
        raise HTTPException(
            status_code=409,
            detail=(
                "Cannot delete this working day because scheduled "
                "sessions exist for this cohort, term and day. "
                "Move or remove those sessions first."
            ),
        )

    service.delete_cohort_term_working_day(db, record)

    return None