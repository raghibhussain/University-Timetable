
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


MaintenanceType = Literal["Repair", "Cleaning", "Inspection", "Other"]
MaintenanceStatus = Literal[
    "Scheduled", "In Progress", "Completed", "Cancelled"
]


class RoomMaintenanceCreate(BaseModel):
    room_id: int = Field(gt=0)
    start_datetime: datetime
    end_datetime: datetime
    maintenance_type: MaintenanceType
    description: str | None = None
    status: MaintenanceStatus = "Scheduled"

    @model_validator(mode="after")
    def validate_datetime(self):
        if self.end_datetime <= self.start_datetime:
            raise ValueError("end_datetime must be later than start_datetime")

        if (
            self.start_datetime.tzinfo is None
            or self.end_datetime.tzinfo is None
        ):
            raise ValueError("Datetime values must include timezone information")

        return self


class RoomMaintenanceUpdate(BaseModel):
    room_id: int | None = Field(default=None, gt=0)
    start_datetime: datetime | None = None
    end_datetime: datetime | None = None
    maintenance_type: MaintenanceType | None = None
    description: str | None = None
    status: MaintenanceStatus | None = None

    @model_validator(mode="after")
    def validate_datetime(self):
        if (
            self.start_datetime is not None
            and self.start_datetime.tzinfo is None
        ):
            raise ValueError("start_datetime must include timezone information")

        if (
            self.end_datetime is not None
            and self.end_datetime.tzinfo is None
        ):
            raise ValueError("end_datetime must include timezone information")

        if (
            self.start_datetime is not None
            and self.end_datetime is not None
            and self.end_datetime <= self.start_datetime
        ):
            raise ValueError("end_datetime must be later than start_datetime")

        return self


class RoomMaintenanceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    room_id: int
    start_datetime: datetime
    end_datetime: datetime
    maintenance_type: str
    description: str | None
    status: str
