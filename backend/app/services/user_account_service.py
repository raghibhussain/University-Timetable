import secrets
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.core.config import settings
from backend.app.core.password import hash_password
from backend.app.models.user_account import UserAccount


def create_user_account(db: Session, data: dict):
    password = data.pop("password", None)

    if password:
        data["password_hash"] = hash_password(password)
        data["setup_token"] = None
        data["setup_token_expires_at"] = None
    else:
        data["password_hash"] = None
        data["setup_token"] = secrets.token_urlsafe(32)
        data["setup_token_expires_at"] = datetime.now(timezone.utc) + timedelta(
            hours=settings.PASSWORD_SETUP_EXPIRE_HOURS
        )

    record = UserAccount(**data)

    db.add(record)
    db.commit()
    db.refresh(record)

    return record


def get_user_account(db: Session, account_id: int):
    return db.get(UserAccount, account_id)


def get_user_accounts(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    role: str | None = None,
    is_active: bool | None = None,
):
    query = select(UserAccount)

    if role is not None:
        query = query.where(UserAccount.role == role)

    if is_active is not None:
        query = query.where(UserAccount.is_active == is_active)

    query = (
        query.order_by(UserAccount.id)
        .offset(skip)
        .limit(limit)
    )

    return db.scalars(query).all()


def update_user_account(
    db: Session,
    record: UserAccount,
    updates: dict,
):
    if "password" in updates:
        password = updates.pop("password")

        if password is not None:
            updates["password_hash"] = hash_password(password)
            updates["setup_token"] = None
            updates["setup_token_expires_at"] = None

    for key, value in updates.items():
        setattr(record, key, value)

    db.commit()
    db.refresh(record)

    return record


def delete_user_account(db: Session, record: UserAccount):
    db.delete(record)
    db.commit()
