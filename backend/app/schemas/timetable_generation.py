
from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


GenerationStatus = Literal[
    "Queued", "Running", "Succeeded", "Failed", "Infeasible", "Cancelled"
]


class TimetableGenerationCreate(BaseModel):
    timetable_id: int = Field(gt=0)
    status: GenerationStatus = "Queued"
    solver_status: str | None = Field(default=None, max_length=30)
    solver_name: str = Field(default="OR-Tools CP-SAT", max_length=50)
    started_at: datetime | None = None
    completed_at: datetime | None = None
    duration_ms: int | None = Field(default=None, ge=0)
    objective_score: float | None = None
    solver_parameters: dict[str, Any] | None = None
    result_summary: dict[str, Any] | None = None
    error_message: str | None = None


class TimetableGenerationUpdate(BaseModel):
    timetable_id: int | None = Field(default=None, gt=0)
    status: GenerationStatus | None = None
    solver_status: str | None = Field(default=None, max_length=30)
    solver_name: str | None = Field(default=None, max_length=50)
    started_at: datetime | None = None
    completed_at: datetime | None = None
    duration_ms: int | None = Field(default=None, ge=0)
    objective_score: float | None = None
    solver_parameters: dict[str, Any] | None = None
    result_summary: dict[str, Any] | None = None
    error_message: str | None = None


class TimetableGenerationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    timetable_id: int
    status: str
    solver_status: str | None
    solver_name: str
    started_at: datetime | None
    completed_at: datetime | None
    duration_ms: int | None
    objective_score: float | None
    solver_parameters: dict[str, Any] | None
    result_summary: dict[str, Any] | None
    error_message: str | None
