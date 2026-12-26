
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


AvailabilityType = Literal["Available", "Unavailable"]


class RoomAvailabilityCreate(BaseModel):
    room_id: int = Field(gt=0)
    time_slot_id: int = Field(gt=0)
    availability_type: AvailabilityType


class RoomAvailabilityUpdate(BaseModel):
    room_id: int | None = Field(default=None, gt=0)
    time_slot_id: int | None = Field(default=None, gt=0)
    availability_type: AvailabilityType | None = None


class RoomAvailabilityResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    room_id: int
    time_slot_id: int
    availability_type: str
