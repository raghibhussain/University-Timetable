from pydantic import BaseModel, ConfigDict, Field


class ProgrammeSemesterCreate(BaseModel):
    programme_id: int = Field(gt=0)
    semester_number: int = Field(ge=1)


class ProgrammeSemesterUpdate(BaseModel):
    programme_id: int | None = Field(default=None, gt=0)
    semester_number: int | None = Field(default=None, ge=1)


class ProgrammeSemesterResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    programme_id: int
    semester_number: int