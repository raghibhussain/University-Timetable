from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.api.deps import require_any_role, require_roles
from backend.app.core.database import get_db
from backend.app.models.user_account import UserAccount
from backend.app.schemas.ai import (
    AIChatRequest,
    AIChatResponse,
    AIHealthResponse,
)
from backend.app.services import ai_service


router = APIRouter(prefix="/ai", tags=["AI Assistant"])

ai_user = require_roles("Admin", "Teacher", "Student")


@router.post("/chat", response_model=AIChatResponse)
def ai_chat(
    payload: AIChatRequest,
    current_user: UserAccount = Depends(ai_user),
    db: Session = Depends(get_db),
):
    reply = ai_service.chat(
        db,
        current_user,
        payload.message.strip(),
        payload.mode,
        [item.model_dump() for item in payload.history],
    )

    return AIChatResponse(
        reply=reply,
        model=ai_service.settings.OLLAMA_MODEL,
        mode=payload.mode,
    )


@router.get("/health", response_model=AIHealthResponse)
def ai_health(
    _: UserAccount = Depends(require_any_role),
):
    return ai_service.check_ollama_health()
