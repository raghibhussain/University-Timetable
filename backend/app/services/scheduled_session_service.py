
from sqlalchemy.orm import Session

from backend.app.models.scheduled_session import ScheduledSession
from backend.app.schemas.scheduled_session import (
    ScheduledSessionCreate,
    ScheduledSessionUpdate,
)


def get_scheduled_sessions(db: Session, skip: int = 0, limit: int = 100):
    return db.query(ScheduledSession).offset(skip).limit(limit).all()


def get_scheduled_session(db: Session, session_id: int):
    return db.query(ScheduledSession).filter(
        ScheduledSession.id == session_id
    ).first()


def create_scheduled_session(db: Session, data: ScheduledSessionCreate):
    record = ScheduledSession(**data.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def update_scheduled_session(
    db: Session,
    record: ScheduledSession,
    data: ScheduledSessionUpdate,
):
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(record, key, value)

    db.commit()
    db.refresh(record)
    return record


def delete_scheduled_session(db: Session, record: ScheduledSession):
    db.delete(record)
    db.commit()
