
from datetime import time

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.models.timetable import Timetable
from backend.app.models.course_offering import CourseOffering
from backend.app.models.teaching_assignment import TeachingAssignment
from backend.app.models.room import Room
from backend.app.models.scheduled_session import ScheduledSession
from backend.app.schemas.scheduled_session import (
    ScheduledSessionCreate,
    ScheduledSessionUpdate,
    ScheduledSessionResponse,
)
from backend.app.services import scheduled_session_service as service


router = APIRouter(
    prefix="/scheduled-sessions",
    tags=["Scheduled Sessions"],
)


def validate_references(
    db: Session,
    timetable_id: int,
    course_offering_id: int,
    teaching_assignment_id: int | None,
    room_id: int | None,
):
    if not db.query(Timetable).filter(Timetable.id == timetable_id).first():
        raise HTTPException(status_code=404, detail="Timetable not found")

    if not db.query(CourseOffering).filter(
        CourseOffering.id == course_offering_id
    ).first():
        raise HTTPException(status_code=404, detail="Course offering not found")

    if teaching_assignment_id is not None:
        if not db.query(TeachingAssignment).filter(
            TeachingAssignment.id == teaching_assignment_id
        ).first():
            raise HTTPException(
                status_code=404,
                detail="Teaching assignment not found",
            )

    if room_id is not None:
        if not db.query(Room).filter(Room.id == room_id).first():
            raise HTTPException(status_code=404, detail="Room not found")


@router.post("/", response_model=ScheduledSessionResponse, status_code=201)
def create_session(
    data: ScheduledSessionCreate,
    db: Session = Depends(get_db),
):
    validate_references(
        db,
        data.timetable_id,
        data.course_offering_id,
        data.teaching_assignment_id,
        data.room_id,
    )

    try:
        return service.create_scheduled_session(db, data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Scheduled session violates a database constraint",
        )


@router.get("/", response_model=list[ScheduledSessionResponse])
def list_sessions(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    timetable_id: int | None = Query(None, gt=0),
    course_offering_id: int | None = Query(None, gt=0),
    room_id: int | None = Query(None, gt=0),
    day_of_week: int | None = Query(None, ge=0, le=5),
    db: Session = Depends(get_db),
):
    query = db.query(ScheduledSession)

    if timetable_id is not None:
        query = query.filter(ScheduledSession.timetable_id == timetable_id)

    if course_offering_id is not None:
        query = query.filter(
            ScheduledSession.course_offering_id == course_offering_id
        )

    if room_id is not None:
        query = query.filter(ScheduledSession.room_id == room_id)

    if day_of_week is not None:
        query = query.filter(ScheduledSession.day_of_week == day_of_week)

    return query.offset(skip).limit(limit).all()


@router.get("/{session_id}", response_model=ScheduledSessionResponse)
def get_session(session_id: int, db: Session = Depends(get_db)):
    record = service.get_scheduled_session(db, session_id)

    if not record:
        raise HTTPException(status_code=404, detail="Scheduled session not found")

    return record


@router.patch("/{session_id}", response_model=ScheduledSessionResponse)
def update_session(
    session_id: int,
    data: ScheduledSessionUpdate,
    db: Session = Depends(get_db),
):
    record = service.get_scheduled_session(db, session_id)

    if not record:
        raise HTTPException(status_code=404, detail="Scheduled session not found")

    updates = data.model_dump(exclude_unset=True)

    timetable_id = updates.get("timetable_id", record.timetable_id)
    course_offering_id = updates.get(
        "course_offering_id", record.course_offering_id
    )
    teaching_assignment_id = updates.get(
        "teaching_assignment_id", record.teaching_assignment_id
    )
    room_id = updates.get("room_id", record.room_id)

    validate_references(
        db,
        timetable_id,
        course_offering_id,
        teaching_assignment_id,
        room_id,
    )

    start_time = updates.get("start_time", record.start_time)
    end_time = updates.get("end_time", record.end_time)

    if end_time <= start_time:
        raise HTTPException(
            status_code=422,
            detail="end_time must be later than start_time",
        )

    if start_time < time(8, 30) or end_time > time(17, 30):
        raise HTTPException(
            status_code=422,
            detail="Session must be between 08:30 and 17:30",
        )

    try:
        return service.update_scheduled_session(db, record, data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Database constraint violation")


@router.delete("/{session_id}", status_code=204)
def delete_session(session_id: int, db: Session = Depends(get_db)):
    record = service.get_scheduled_session(db, session_id)

    if not record:
        raise HTTPException(status_code=404, detail="Scheduled session not found")

    service.delete_scheduled_session(db, record)
    return None
