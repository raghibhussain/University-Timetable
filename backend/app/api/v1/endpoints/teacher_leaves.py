
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.models.teacher import Teacher
from backend.app.schemas.teacher_leave import (
    TeacherLeaveCreate,
    TeacherLeaveUpdate,
    TeacherLeaveResponse,
)
from backend.app.services import teacher_leave_service as service


router = APIRouter(prefix="/teacher-leaves", tags=["Teacher Leaves"])


def validate_teacher(db: Session, teacher_id: int):
    if not db.query(Teacher).filter(Teacher.id == teacher_id).first():
        raise HTTPException(status_code=404, detail="Teacher not found")


@router.post("/", response_model=TeacherLeaveResponse, status_code=201)
def create_leave(data: TeacherLeaveCreate, db: Session = Depends(get_db)):
    validate_teacher(db, data.teacher_id)

    try:
        return service.create_teacher_leave(db, data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Leave conflicts with database constraints")


@router.get("/", response_model=list[TeacherLeaveResponse])
def list_leaves(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    teacher_id: int | None = Query(None, gt=0),
    status: str | None = Query(None, pattern="^(Pending|Approved|Rejected)$"),
    db: Session = Depends(get_db),
):
    query = db.query(service.TeacherLeave)

    if teacher_id is not None:
        query = query.filter(service.TeacherLeave.teacher_id == teacher_id)

    if status is not None:
        query = query.filter(service.TeacherLeave.status == status)

    return query.offset(skip).limit(limit).all()


@router.get("/{leave_id}", response_model=TeacherLeaveResponse)
def get_leave(leave_id: int, db: Session = Depends(get_db)):
    leave = service.get_teacher_leave(db, leave_id)

    if not leave:
        raise HTTPException(status_code=404, detail="Teacher leave not found")

    return leave


@router.patch("/{leave_id}", response_model=TeacherLeaveResponse)
def update_leave(
    leave_id: int,
    data: TeacherLeaveUpdate,
    db: Session = Depends(get_db),
):
    leave = service.get_teacher_leave(db, leave_id)

    if not leave:
        raise HTTPException(status_code=404, detail="Teacher leave not found")

    updates = data.model_dump(exclude_unset=True)

    validate_teacher(db, updates.get("teacher_id", leave.teacher_id))

    start_date = updates.get("start_date", leave.start_date)
    end_date = updates.get("end_date", leave.end_date)

    if end_date < start_date:
        raise HTTPException(status_code=422, detail="end_date cannot be before start_date")

    try:
        return service.update_teacher_leave(db, leave, data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Leave conflicts with database constraints")


@router.delete("/{leave_id}", status_code=204)
def delete_leave(leave_id: int, db: Session = Depends(get_db)):
    leave = service.get_teacher_leave(db, leave_id)

    if not leave:
        raise HTTPException(status_code=404, detail="Teacher leave not found")

    service.delete_teacher_leave(db, leave)
    return None
