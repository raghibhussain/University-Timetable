from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from backend.app.api.deps import require_any_role
from backend.app.core.database import get_db
from backend.app.models.user_account import UserAccount
from backend.app.schemas.me import (
    MyCourse,
    MyTimetableResponse,
    SummaryResponse,
    TimetableOption,
)
from backend.app.services import dashboard_service


router = APIRouter(
    prefix="/me",
    tags=["My Dashboard"],
    dependencies=[Depends(require_any_role)],
)


@router.get("/timetables", response_model=list[TimetableOption])
def my_timetables(
    current_user: UserAccount = Depends(require_any_role),
    db: Session = Depends(get_db),
):
    return dashboard_service.list_timetables_for_user(db, current_user)


@router.get("/timetable", response_model=MyTimetableResponse)
def my_timetable(
    timetable_id: int | None = Query(default=None, gt=0),
    current_user: UserAccount = Depends(require_any_role),
    db: Session = Depends(get_db),
):
    return dashboard_service.get_my_timetable(db, current_user, timetable_id)


@router.get("/courses", response_model=list[MyCourse])
def my_courses(
    current_user: UserAccount = Depends(require_any_role),
    db: Session = Depends(get_db),
):
    return dashboard_service.get_my_courses(db, current_user)


@router.get("/summary", response_model=SummaryResponse)
def my_summary(
    current_user: UserAccount = Depends(require_any_role),
    db: Session = Depends(get_db),
):
    return dashboard_service.get_summary(db, current_user)
