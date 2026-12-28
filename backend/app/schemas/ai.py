from typing import Literal

from pydantic import BaseModel, Field


AI_MODE = Literal["general", "study_plan", "task_plan", "class_prep", "admin_plan"]


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=4000)


class AIChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    mode: AI_MODE = "general"
    history: list[ChatMessage] = Field(default_factory=list, max_length=10)


class AIChatResponse(BaseModel):
    reply: str
    model: str
    mode: str


class AIHealthResponse(BaseModel):
    available: bool
    model: str
    model_ready: bool
    message: str
