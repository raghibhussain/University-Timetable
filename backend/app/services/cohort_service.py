from sqlalchemy.orm import Session

from backend.app.models.cohort import Cohort
from backend.app.schemas.cohort import CohortCreate, CohortUpdate


def get_cohorts(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    programme_id: int | None = None
):
    query = db.query(Cohort)

    if programme_id is not None:
        query = query.filter(Cohort.programme_id == programme_id)

    return query.offset(skip).limit(limit).all()


def get_cohort(db: Session, cohort_id: int):
    return db.query(Cohort).filter(Cohort.id == cohort_id).first()


def create_cohort(db: Session, cohort_data: CohortCreate):
    cohort = Cohort(**cohort_data.model_dump())

    db.add(cohort)
    db.commit()
    db.refresh(cohort)

    return cohort


def update_cohort(
    db: Session,
    cohort: Cohort,
    cohort_data: CohortUpdate
):
    update_data = cohort_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(cohort, field, value)

    db.commit()
    db.refresh(cohort)

    return cohort


def delete_cohort(db: Session, cohort: Cohort):
    db.delete(cohort)
    db.commit()