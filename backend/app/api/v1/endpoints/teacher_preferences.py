from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.api.deps import require_admin, require_teacher_or_admin
from backend.app.core.database import get_db
from backend.app.models.teacher import Teacher
from backend.app.models.user_account import UserAccount
from backend.app.schemas.teacher_preference import (
    TeacherPreferenceCreate,
    TeacherPreferenceUpdate,
    TeacherPreferenceResponse,
)
from backend.app.services import teacher_preference_service as service


router = APIRouter(prefix="/teacher-preferences", tags=["Teacher Preferences"])


def validate_teacher(db: Session, teacher_id: int):
    if not db.query(Teacher).filter(Teacher.id == teacher_id).first():
        raise HTTPException(status_code=404, detail="Teacher not found")


def resolve_teacher_scope(current_user: UserAccount, teacher_id: int | None) -> int | None:
    """Teachers are always limited to their own teacher_id. Admins are not limited."""
    if current_user.role == "Admin":
        return teacher_id

    if current_user.teacher_id is None:
        raise HTTPException(status_code=403, detail="No teacher profile linked to this account")

    if teacher_id is not None and teacher_id != current_user.teacher_id:
        raise HTTPException(
            status_code=403,
            detail="Teachers can only access their own preferences",
        )

    return current_user.teacher_id


def ensure_owner(current_user: UserAccount, record_teacher_id: int):
    if current_user.role == "Admin":
        return

    if record_teacher_id != current_user.teacher_id:
        raise HTTPException(
            status_code=403,
            detail="Teachers can only access their own preferences",
        )


@router.post("/", response_model=TeacherPreferenceResponse, status_code=201)
def create_preference(
    data: TeacherPreferenceCreate,
    current_user: UserAccount = Depends(require_teacher_or_admin),
    db: Session = Depends(get_db),
):
    scoped_teacher_id = resolve_teacher_scope(current_user, data.teacher_id)
    validate_teacher(db, scoped_teacher_id)

    payload = data.model_copy(update={"teacher_id": scoped_teacher_id})

    try:
        return service.create_teacher_preference(db, payload)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="This teacher already has a preference or the data violates a database constraint",
        )


@router.get("/", response_model=list[TeacherPreferenceResponse])
def list_preferences(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    teacher_id: int | None = Query(None, gt=0),
    current_user: UserAccount = Depends(require_teacher_or_admin),
    db: Session = Depends(get_db),
):
    scoped_teacher_id = resolve_teacher_scope(current_user, teacher_id)

    query = db.query(service.TeacherPreference)

    if scoped_teacher_id is not None:
        query = query.filter(service.TeacherPreference.teacher_id == scoped_teacher_id)

    return query.offset(skip).limit(limit).all()


@router.get("/{preference_id}", response_model=TeacherPreferenceResponse)
def get_preference(
    preference_id: int,
    current_user: UserAccount = Depends(require_teacher_or_admin),
    db: Session = Depends(get_db),
):
    preference = service.get_teacher_preference(db, preference_id)

    if not preference:
        raise HTTPException(status_code=404, detail="Teacher preference not found")

    ensure_owner(current_user, preference.teacher_id)
    return preference


@router.patch("/{preference_id}", response_model=TeacherPreferenceResponse)
def update_preference(
    preference_id: int,
    data: TeacherPreferenceUpdate,
    current_user: UserAccount = Depends(require_teacher_or_admin),
    db: Session = Depends(get_db),
):
    preference = service.get_teacher_preference(db, preference_id)

    if not preference:
        raise HTTPException(status_code=404, detail="Teacher preference not found")

    ensure_owner(current_user, preference.teacher_id)

    updates = data.model_dump(exclude_unset=True)

    if current_user.role != "Admin":
        if "teacher_id" in updates and updates["teacher_id"] != preference.teacher_id:
            raise HTTPException(
                status_code=403,
                detail="Teachers cannot move a preference to another teacher",
            )
        updates.pop("teacher_id", None)

    validate_teacher(db, updates.get("teacher_id", preference.teacher_id))
    parsed_updates = TeacherPreferenceUpdate.model_validate(updates)

    try:
        return service.update_teacher_preference(db, preference, parsed_updates)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="This teacher already has a preference or the data violates a database constraint",
        )


@router.delete("/{preference_id}", status_code=204)
def delete_preference(
    preference_id: int,
    current_user: UserAccount = Depends(require_admin),
    db: Session = Depends(get_db),
):
    preference = service.get_teacher_preference(db, preference_id)

    if not preference:
        raise HTTPException(status_code=404, detail="Teacher preference not found")

    service.delete_teacher_preference(db, preference)
    return None
