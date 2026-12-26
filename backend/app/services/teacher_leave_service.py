
from sqlalchemy.orm import Session

from backend.app.models.teacher_leave import TeacherLeave
from backend.app.schemas.teacher_leave import (
    TeacherLeaveCreate,
    TeacherLeaveUpdate,
)


def get_teacher_leaves(db: Session, skip: int = 0, limit: int = 100):
    return db.query(TeacherLeave).offset(skip).limit(limit).all()


def get_teacher_leave(db: Session, leave_id: int):
    return db.query(TeacherLeave).filter(
        TeacherLeave.id == leave_id
    ).first()


def create_teacher_leave(db: Session, leave: TeacherLeaveCreate):
    db_leave = TeacherLeave(**leave.model_dump())
    db.add(db_leave)
    db.commit()
    db.refresh(db_leave)
    return db_leave


def update_teacher_leave(
    db: Session,
    db_leave: TeacherLeave,
    leave: TeacherLeaveUpdate,
):
    for key, value in leave.model_dump(exclude_unset=True).items():
        setattr(db_leave, key, value)

    db.commit()
    db.refresh(db_leave)
    return db_leave


def delete_teacher_leave(db: Session, db_leave: TeacherLeave):
    db.delete(db_leave)
    db.commit()
