
from sqlalchemy.orm import Session

from backend.app.models.timetable_generation import TimetableGeneration
from backend.app.schemas.timetable_generation import (
    TimetableGenerationCreate,
    TimetableGenerationUpdate,
)


def get_generations(db: Session, skip: int = 0, limit: int = 100):
    return db.query(TimetableGeneration).offset(skip).limit(limit).all()


def get_generation(db: Session, generation_id: int):
    return db.query(TimetableGeneration).filter(
        TimetableGeneration.id == generation_id
    ).first()


def create_generation(db: Session, data: TimetableGenerationCreate):
    record = TimetableGeneration(**data.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def update_generation(
    db: Session,
    record: TimetableGeneration,
    data: TimetableGenerationUpdate,
):
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(record, key, value)

    db.commit()
    db.refresh(record)
    return record


def delete_generation(db: Session, record: TimetableGeneration):
    db.delete(record)
    db.commit()
