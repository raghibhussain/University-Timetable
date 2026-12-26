from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from backend.app.core.database import get_db
from backend.app.models.timetable import Timetable
from backend.app.schemas.timetable_change_log import (
    TimetableChangeLogCreate,
    TimetableChangeLogRead,
)
from backend.app.services import timetable_change_log_service as service


router = APIRouter(
    prefix="/timetable-change-logs",
    tags=["Timetable Change Logs"],
)


@router.post(
    "/",
    response_model=TimetableChangeLogRead,
    status_code=status.HTTP_201_CREATED,
)
def create_change_log(
    payload: TimetableChangeLogCreate,
    db: Session = Depends(get_db),
):
    timetable = db.get(Timetable, payload.timetable_id)

    if not timetable:
        raise HTTPException(
            status_code=404,
            detail="Timetable not found",
        )

    try:
        return service.create_change_log(
            db,
            payload.model_dump(),
        )
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Unable to create timetable change log",
        )


@router.get(
    "/",
    response_model=list[TimetableChangeLogRead],
)
def get_change_logs(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    timetable_id: int | None = Query(default=None, gt=0),
    change_type: str | None = Query(default=None, min_length=1),
    db: Session = Depends(get_db),
):
    return service.get_change_logs(
        db,
        skip=skip,
        limit=limit,
        timetable_id=timetable_id,
        change_type=change_type,
    )


@router.get(
    "/{log_id}",
    response_model=TimetableChangeLogRead,
)
def get_change_log(
    log_id: int,
    db: Session = Depends(get_db),
):
    record = service.get_change_log(db, log_id)

    if not record:
        raise HTTPException(
            status_code=404,
            detail="Timetable change log not found",
        )

    return record