
from sqlalchemy.orm import Session

from backend.app.models.timetable import Timetable
from backend.app.schemas.timetable import TimetableCreate, TimetableUpdate


def get_timetables(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Timetable).offset(skip).limit(limit).all()


def get_timetable(db: Session, timetable_id: int):
    return db.query(Timetable).filter(Timetable.id == timetable_id).first()


def create_timetable(db: Session, data: TimetableCreate):
    record = Timetable(**data.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def update_timetable(db: Session, record: Timetable, data: TimetableUpdate):
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(record, key, value)

    db.commit()
    db.refresh(record)
    return record


def delete_timetable(db: Session, record: Timetable):
    db.delete(record)
    db.commit()
