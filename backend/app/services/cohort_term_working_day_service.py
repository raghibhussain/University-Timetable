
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

def get_configured_working_days(
    db: Session,
    cohort_id: int,
    academic_term_id: int,
) -> set[int]:
    """
    Return configured working days for a cohort and academic term.

    Raises ValueError if no working days are configured.
    """

    working_days = {
        record.day_of_week
        for record in db.query(CohortTermWorkingDay).filter(
            CohortTermWorkingDay.cohort_id == cohort_id,
            CohortTermWorkingDay.academic_term_id == academic_term_id,
        ).all()
    }

    if not working_days:
        raise ValueError(
            f"No working days configured for cohort {cohort_id} "
            f"in academic term {academic_term_id}"
        )

    return working_days


def validate_session_day(
    day_of_week: int,
    working_days: set[int],
) -> None:
    """
    Ensure a scheduled session uses a configured working day.
    """

    if day_of_week not in range(6):
        raise ValueError(
            "Sunday or an invalid day cannot have scheduled sessions"
        )

    if day_of_week not in working_days:
        raise ValueError(
            f"Day {day_of_week} is not configured as a working day"
        )