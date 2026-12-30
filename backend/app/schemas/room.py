from pydantic import BaseModel, ConfigDict, Field


class RoomCreate(BaseModel):
    room_number: str = Field(min_length=1, max_length=30)
    building: str = Field(min_length=1, max_length=100)
    room_type: str = Field(min_length=1, max_length=50)
    name: str | None = Field(default=None, max_length=150)
    capacity: int | None = Field(default=None, gt=0)
    floor: int | None = None
    description: str | None = None
    equipment: str | None = None
    other_facilities: str | None = None
    lab_in_charge: str | None = Field(default=None, max_length=120)
    system_count: int | None = Field(default=None, ge=0)
    capacity_note: str | None = None
    is_active: bool = True


class RoomUpdate(BaseModel):
    room_number: str | None = Field(default=None, min_length=1, max_length=30)
    building: str | None = Field(default=None, min_length=1, max_length=100)
    room_type: str | None = Field(default=None, min_length=1, max_length=50)
    name: str | None = Field(default=None, max_length=150)
    capacity: int | None = Field(default=None, gt=0)
    floor: int | None = None
    description: str | None = None
    equipment: str | None = None
    other_facilities: str | None = None
    lab_in_charge: str | None = Field(default=None, max_length=120)
    system_count: int | None = Field(default=None, ge=0)
    capacity_note: str | None = None
    is_active: bool | None = None


class RoomResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    room_number: str
    building: str
    room_type: str
    name: str | None
    capacity: int | None
    floor: int | None
    description: str | None
    equipment: str | None
    other_facilities: str | None
    lab_in_charge: str | None
    system_count: int | None
    capacity_note: str | None
    is_active: bool
