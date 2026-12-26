
from pydantic import BaseModel, ConfigDict, Field


class RoomCreate(BaseModel):
    room_number: str = Field(min_length=1, max_length=30)
    building: str = Field(min_length=1, max_length=100)
    room_type: str = Field(min_length=1, max_length=50)
    capacity: int = Field(gt=0)
    floor: int | None = None
    is_active: bool = True


class RoomUpdate(BaseModel):
    room_number: str | None = Field(default=None, min_length=1, max_length=30)
    building: str | None = Field(default=None, min_length=1, max_length=100)
    room_type: str | None = Field(default=None, min_length=1, max_length=50)
    capacity: int | None = Field(default=None, gt=0)
    floor: int | None = None
    is_active: bool | None = None


class RoomResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    room_number: str
    building: str
    room_type: str
    capacity: int
    floor: int | None
    is_active: bool
