from pathlib import Path

from dotenv import dotenv_values
from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parents[3]
BACKEND_ENV_LOCAL = PROJECT_ROOT / "backend" / ".env.local"
FRONTEND_ENV_LOCAL = PROJECT_ROOT / "frontend" / ".env.local"


class Settings(BaseSettings):
    DB_USER: str
    DB_PASSWORD: str
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_NAME: str = "university_timetable"

    # Auth (JWT). If JWT_SECRET_KEY is not set, a random secret is stored once in .jwt_secret.
    JWT_SECRET_KEY: str | None = None
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480
    JWT_SECRET_FILE: str = str(PROJECT_ROOT / ".jwt_secret")

    # CORS (comma-separated origins allowed to call the API from a browser)
    CORS_ORIGINS: str = "http://localhost:3000,http://127.0.0.1:3000"
    # Regex for local dev origins on any port (e.g. 3001 when port 3000 is busy)
    CORS_ORIGIN_REGEX: str = r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$"

    # Frontend base URL. New-user emails link to {FRONTEND_URL}/auth_reg?token=...
    FRONTEND_URL: str = "http://127.0.0.1:3000"

    # New account setup link lifetime
    PASSWORD_SETUP_EXPIRE_HOURS: int = 24

    # Web3Forms email delivery. The key can also be named "key" in backend/.env.local.
    WEB3FORMS_API_KEY: str | None = None
    WEB3FORMS_URL: str = "https://api.web3forms.com/submit"

    # Ollama (AI assistant)
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3.1"
    OLLAMA_TIMEOUT_SECONDS: int = 120
    OLLAMA_CHAT_TIMEOUT_SECONDS: int = 600

    model_config = SettingsConfigDict(
        env_file=(str(PROJECT_ROOT / ".env"), str(BACKEND_ENV_LOCAL)),
        env_file_encoding="utf-8",
        extra="ignore",
    )


def _read_web3forms_key() -> str | None:
    """Read the Web3Forms key from .env.local files (key name "key" or WEB3FORMS_API_KEY)."""
    for path in (BACKEND_ENV_LOCAL, FRONTEND_ENV_LOCAL):
        if not path.exists():
            continue

        values = dotenv_values(path)
        key = values.get("WEB3FORMS_API_KEY") or values.get("key")

        if key:
            return key.strip()

    return None


settings = Settings()

if not settings.WEB3FORMS_API_KEY:
    settings.WEB3FORMS_API_KEY = _read_web3forms_key()
