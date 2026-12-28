from datetime import time

from pydantic import BaseModel


class TimetableOption(BaseModel):
    id: int
    name: str
    version_number: int
    status: str
    academic_term_id: int
    term_name: str | None = None
    term_code: str | None = None


class MySession(BaseModel):
    id: int
    timetable_id: int
    timetable_name: str
    day_of_week: int
    start_time: time
    end_time: time
    session_type: str
    course_offering_id: int
    course_code: str | None = None
    course_title: str | None = None
    teacher_name: str | None = None
    room_name: str | None = None
    room_building: str | None = None
    cohort_code: str | None = None


class MyTimetableResponse(BaseModel):
    timetable: TimetableOption | None = None
    sessions: list[MySession] = []


class MyCourse(BaseModel):
    offering_id: int
    course_code: str | None = None
    course_title: str | None = None
    credit_hours: float | None = None
    course_type: str | None = None
    cohort_code: str | None = None
    term_name: str | None = None
    term_code: str | None = None
    status: str | None = None
    teachers: list[str] = []
    session_count: int = 0


class SummaryResponse(BaseModel):
    role: str
    stats: dict[str, int]
