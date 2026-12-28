from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

import jwt

from backend.app.core.database import get_db
from backend.app.core.security import decode_access_token
from backend.app.models.user_account import UserAccount


bearer_scheme = HTTPBearer(auto_error=False)

ROLE_ADMIN = "Admin"
ROLE_TEACHER = "Teacher"
ROLE_STUDENT = "Student"


def _unauthorized(detail: str = "Not authenticated") -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
        headers={"WWW-Authenticate": "Bearer"},
    )


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> UserAccount:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise _unauthorized()

    try:
        payload = decode_access_token(credentials.credentials)
    except jwt.ExpiredSignatureError:
        raise _unauthorized("Token has expired")
    except jwt.PyJWTError:
        raise _unauthorized("Invalid token")

    subject = payload.get("sub")

    if not subject or not str(subject).isdigit():
        raise _unauthorized("Invalid token")

    account = db.get(UserAccount, int(subject))

    if account is None or not account.is_active:
        raise _unauthorized("Account is not active")

    return account


def require_roles(*roles: str):
    def checker(current_user: UserAccount = Depends(get_current_user)) -> UserAccount:
        if current_user.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to access this resource",
            )

        return current_user

    return checker


require_admin = require_roles(ROLE_ADMIN)
require_teacher_or_admin = require_roles(ROLE_ADMIN, ROLE_TEACHER)
require_any_role = require_roles(ROLE_ADMIN, ROLE_TEACHER, ROLE_STUDENT)
