
from sqlalchemy.orm import Session

from backend.app.models.cohort_term_working_day import CohortTermWorkingDay
from backend.app.schemas.cohort_term_working_day import (
    CohortTermWorkingDayCreate,
    CohortTermWorkingDayUpdate,
)


def get_cohort_term_working_days(
    db: Session, skip: int = 0, limit: int = 100
):
    return db.query(CohortTermWorkingDay).offset(skip).limit(limit).all()


def get_cohort_term_working_day(db: Session, working_day_id: int):
    return db.query(CohortTermWorkingDay).filter(
        CohortTermWorkingDay.id == working_day_id
    ).first()


def create_cohort_term_working_day(
    db: Session, data: CohortTermWorkingDayCreate
):
    record = CohortTermWorkingDay(**data.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def update_cohort_term_working_day(
    db: Session,
    record: CohortTermWorkingDay,
    data: CohortTermWorkingDayUpdate,
):
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(record, key, value)

    db.commit()
    db.refresh(record)
    return record


def delete_cohort_term_working_day(db: Session, record: CohortTermWorkingDay):
    db.delete(record)
    db.commit()
