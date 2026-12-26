from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models.timetable_change_log import TimetableChangeLog


def create_change_log(db: Session, data: dict):
    record = TimetableChangeLog(**data)
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def get_change_log(db: Session, log_id: int):
    return db.get(TimetableChangeLog, log_id)


def get_change_logs(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    timetable_id: int | None = None,
    change_type: str | None = None,
):
    query = select(TimetableChangeLog)

    if timetable_id is not None:
        query = query.where(
            TimetableChangeLog.timetable_id == timetable_id
        )

    if change_type is not None:
        query = query.where(
            TimetableChangeLog.change_type == change_type
        )

    query = (
        query.order_by(TimetableChangeLog.id.desc())
        .offset(skip)
        .limit(limit)
    )

    return db.scalars(query).all()