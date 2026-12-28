from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from backend.app.core.database import get_db

from backend.app.models.user_account import UserAccount
from backend.app.models.teacher import Teacher
from backend.app.models.student import Student

from backend.app.schemas.user_account import (
    UserAccountCreate,
    UserAccountUpdate,
    UserAccountRead,
)

from backend.app.services import email_service, user_account_service as service


router = APIRouter(
    prefix="/user-accounts",
    tags=["User Accounts"],
)


def validate_account_link(
    db: Session,
    role: str,
    teacher_id: int | None,
    student_id: int | None,
):
    if role == "Admin":
        if teacher_id is not None or student_id is not None:
            raise HTTPException(
                status_code=422,
                detail="Admin account cannot be linked to a teacher or student",
            )

    elif role == "Teacher":
        if student_id is not None:
            raise HTTPException(
                status_code=422,
                detail="Teacher account cannot be linked to a student",
            )

        if teacher_id is not None and not db.get(Teacher, teacher_id):
            raise HTTPException(
                status_code=404,
                detail="Teacher not found",
            )

    elif role == "Student":
        if teacher_id is not None:
            raise HTTPException(
                status_code=422,
                detail="Student account cannot be linked to a teacher",
            )

        if student_id is not None and not db.get(Student, student_id):
            raise HTTPException(
                status_code=404,
                detail="Student not found",
            )


@router.post(
    "/",
    response_model=UserAccountRead,
    status_code=status.HTTP_201_CREATED,
)
def create_user_account(
    payload: UserAccountCreate,
    db: Session = Depends(get_db),
):
    data = payload.model_dump()

    validate_account_link(
        db,
        data["role"],
        data["teacher_id"],
        data["student_id"],
    )

    try:
        record = service.create_user_account(db, data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Email or teacher/student account already exists",
        )

    # Send the one-time setup link. Delivery failure is logged and does not undo the account.
    if record.setup_token:
        email_service.send_password_setup_email(
            record.email,
            email_service.build_password_setup_url(record.setup_token),
        )

    return record


@router.get(
    "/",
    response_model=list[UserAccountRead],
)
def get_user_accounts(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    role: str | None = Query(default=None),
    is_active: bool | None = Query(default=None),
    db: Session = Depends(get_db),
):
    if role is not None and role not in ["Admin", "Teacher", "Student"]:
        raise HTTPException(
            status_code=422,
            detail="Invalid account role",
        )

    return service.get_user_accounts(
        db,
        skip=skip,
        limit=limit,
        role=role,
        is_active=is_active,
    )


@router.get(
    "/{account_id}",
    response_model=UserAccountRead,
)
def get_user_account(
    account_id: int,
    db: Session = Depends(get_db),
):
    record = service.get_user_account(db, account_id)

    if not record:
        raise HTTPException(
            status_code=404,
            detail="User account not found",
        )

    return record


@router.patch(
    "/{account_id}",
    response_model=UserAccountRead,
)
def update_user_account(
    account_id: int,
    payload: UserAccountUpdate,
    db: Session = Depends(get_db),
):
    record = service.get_user_account(db, account_id)

    if not record:
        raise HTTPException(
            status_code=404,
            detail="User account not found",
        )

    updates = payload.model_dump(exclude_unset=True)

    # Existing values use honge agar fields request mein nahi aaye.
    new_role = updates.get("role", record.role)
    new_teacher_id = updates.get("teacher_id", record.teacher_id)
    new_student_id = updates.get("student_id", record.student_id)

    validate_account_link(
        db,
        new_role,
        new_teacher_id,
        new_student_id,
    )

    try:
        return service.update_user_account(
            db,
            record,
            updates,
        )
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Email or teacher/student account already exists",
        )


@router.delete(
    "/{account_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_user_account(
    account_id: int,
    db: Session = Depends(get_db),
):
    record = service.get_user_account(db, account_id)

    if not record:
        raise HTTPException(
            status_code=404,
            detail="User account not found",
        )

    service.delete_user_account(db, record)
    return None