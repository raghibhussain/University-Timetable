
from sqlalchemy.orm import Session

from backend.app.models.teacher_preference import TeacherPreference
from backend.app.schemas.teacher_preference import (
    TeacherPreferenceCreate,
    TeacherPreferenceUpdate,
)


def get_teacher_preferences(db: Session, skip: int = 0, limit: int = 100):
    return db.query(TeacherPreference).offset(skip).limit(limit).all()


def get_teacher_preference(db: Session, preference_id: int):
    return db.query(TeacherPreference).filter(
        TeacherPreference.id == preference_id
    ).first()


def create_teacher_preference(
    db: Session, preference: TeacherPreferenceCreate
):
    db_preference = TeacherPreference(**preference.model_dump())
    db.add(db_preference)
    db.commit()
    db.refresh(db_preference)
    return db_preference


def update_teacher_preference(
    db: Session,
    db_preference: TeacherPreference,
    preference: TeacherPreferenceUpdate,
):
    for key, value in preference.model_dump(exclude_unset=True).items():
        setattr(db_preference, key, value)

    db.commit()
    db.refresh(db_preference)
    return db_preference


def delete_teacher_preference(db: Session, db_preference: TeacherPreference):
    db.delete(db_preference)
    db.commit()
