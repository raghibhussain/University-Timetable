import os
import secrets
from datetime import datetime, timedelta, timezone
from pathlib import Path

import jwt

from backend.app.core.config import settings


ALGORITHM = settings.JWT_ALGORITHM


def _load_secret_key() -> str:
    if settings.JWT_SECRET_KEY:
        return settings.JWT_SECRET_KEY

    secret_file = Path(settings.JWT_SECRET_FILE)

    if secret_file.exists():
        stored = secret_file.read_text(encoding="utf-8").strip()
        if stored:
            return stored

    value = secrets.token_urlsafe(48)
    secret_file.write_text(value, encoding="utf-8")

    try:
        os.chmod(secret_file, 0o600)
    except OSError:
        pass

    return value


SECRET_KEY = _load_secret_key()


def create_access_token(subject: str | int, role: str, extra: dict | None = None) -> tuple[str, int]:
    now = datetime.now(timezone.utc)
    expires_delta = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    expire = now + expires_delta

    payload = {
        "sub": str(subject),
        "role": role,
        "type": "access",
        "iat": int(now.timestamp()),
        "exp": int(expire.timestamp()),
    }

    if extra:
        payload.update(extra)

    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    return token, int(expires_delta.total_seconds())


def decode_access_token(token: str) -> dict:
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

    if payload.get("type") != "access":
        raise jwt.InvalidTokenError("Invalid token type")

    return payload
