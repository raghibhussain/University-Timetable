from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from backend.app.api.deps import get_current_user
from backend.app.core.database import get_db
from backend.app.core.password import hash_password, verify_password
from backend.app.core.security import create_access_token
from backend.app.models.teacher import Teacher
from backend.app.models.student import Student
from backend.app.models.user_account import UserAccount
from backend.app.schemas.auth import (
    AuthUser,
    LoginRequest,
    PasswordSetupInfo,
    PasswordSetupResult,
    SetPasswordRequest,
    TokenResponse,
)


router = APIRouter(prefix="/auth", tags=["Auth"])


def build_auth_user(db: Session, account: UserAccount) -> AuthUser:
    teacher = db.get(Teacher, account.teacher_id) if account.teacher_id else None
    student = db.get(Student, account.student_id) if account.student_id else None

    full_name = None
    if teacher is not None:
        full_name = teacher.full_name
    elif student is not None:
        full_name = student.full_name

    return AuthUser(
        id=account.id,
        email=account.email,
        role=account.role,
        is_active=account.is_active,
        last_login=account.last_login,
        teacher_id=account.teacher_id,
        student_id=account.student_id,
        full_name=full_name,
        teacher=teacher,
        student=student,
    )


def find_account_by_email(db: Session, email: str) -> UserAccount | None:
    trimmed = email.strip()
    account = (
        db.query(UserAccount)
        .filter(UserAccount.email == trimmed)
        .first()
    )

    if account is None:
        account = (
            db.query(UserAccount)
            .filter(UserAccount.email.ilike(trimmed.lower()))
            .first()
        )

    return account


def find_account_by_setup_token(db: Session, token: str) -> UserAccount | None:
    return (
        db.query(UserAccount)
        .filter(UserAccount.setup_token == token.strip())
        .first()
    )


def validate_setup_link(db: Session, token: str) -> UserAccount:
    """Return the pending account for a setup token, or raise an HTTP error."""
    account = find_account_by_setup_token(db, token)

    if account is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="This setup link is invalid or was already used.",
        )

    if not account.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This account is disabled. Contact an administrator.",
        )

    if account.password_hash is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Password is already set. Sign in with your password.",
        )

    if (
        account.setup_token_expires_at is None
        or account.setup_token_expires_at <= datetime.now(timezone.utc)
    ):
        raise HTTPException(
            status_code=status.HTTP_410_GONE,
            detail="This setup link has expired. Ask an administrator to create a new link.",
        )

    return account


def issue_login_response(db: Session, account: UserAccount) -> TokenResponse:
    account.last_login = datetime.now(timezone.utc)
    db.commit()
    db.refresh(account)

    token, expires_in = create_access_token(
        subject=account.id,
        role=account.role,
    )

    return TokenResponse(
        access_token=token,
        expires_in=expires_in,
        user=build_auth_user(db, account),
    )


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    account = find_account_by_email(db, payload.email)

    if account is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    if not account.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This account is disabled. Contact an administrator.",
        )

    if account.password_hash is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Your password is not set yet. Open the link in your email to set it.",
        )

    if not verify_password(payload.password, account.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    return issue_login_response(db, account)


@router.get("/password-setup", response_model=PasswordSetupInfo)
def read_password_setup(
    token: str = Query(min_length=10, max_length=255),
    db: Session = Depends(get_db),
):
    account = validate_setup_link(db, token)

    return PasswordSetupInfo(
        email=account.email,
        role=account.role,
    )


@router.post("/set-password", response_model=PasswordSetupResult)
def set_password(payload: SetPasswordRequest, db: Session = Depends(get_db)):
    if payload.password != payload.confirm_password:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Passwords do not match",
        )

    account = validate_setup_link(db, payload.token)

    account.password_hash = hash_password(payload.password)
    account.setup_token = None
    account.setup_token_expires_at = None
    db.commit()

    return PasswordSetupResult(
        detail="Password set. Sign in with your email and password.",
    )


@router.get("/me", response_model=AuthUser)
def read_me(
    current_user: UserAccount = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return build_auth_user(db, current_user)
