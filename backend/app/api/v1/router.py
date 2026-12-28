from fastapi import APIRouter, Depends

from backend.app.api.deps import (
    require_admin,
    require_teacher_or_admin,
)
from backend.app.api.v1.endpoints import (
    academic_terms,
    ai,
    auth,
    cohorts,
    courses,
    curriculum_courses,
    enrolments,
    faculties,
    departments,
    me,
    programme_semesters,
    programmes,
    students,
    teachers,
    rooms,
    teaching_assignments,
    time_slots,
    course_offerings,
    student_term_registrations,
    teacher_preferences,
    teacher_leaves,
    teacher_availabilities,
    room_availabilities,
    room_maintenances,
    cohort_term_working_days,
    timetables,
    scheduled_sessions,
    timetable_generation_runs,
    timetable_change_logs,
    user_accounts,
)

api_router = APIRouter()

# Public: login and token verification.
api_router.include_router(auth.router)

# Shared role-aware dashboards and AI assistant.
api_router.include_router(me.router)
api_router.include_router(ai.router)

# Admin-only management resources (every request needs an Admin token).
admin_only_routers = [
    faculties.router,
    departments.router,
    programmes.router,
    academic_terms.router,
    cohorts.router,
    programme_semesters.router,
    courses.router,
    curriculum_courses.router,
    students.router,
    teachers.router,
    rooms.router,
    time_slots.router,
    course_offerings.router,
    enrolments.router,
    student_term_registrations.router,
    teaching_assignments.router,
    teacher_availabilities.router,
    teacher_leaves.router,
    room_availabilities.router,
    room_maintenances.router,
    cohort_term_working_days.router,
    timetables.router,
    scheduled_sessions.router,
    timetable_generation_runs.router,
    timetable_change_logs.router,
    user_accounts.router,
]

for resource_router in admin_only_routers:
    api_router.include_router(
        resource_router,
        dependencies=[Depends(require_admin)],
    )

# Teachers can view and edit only their own preferences (checked inside the router).
api_router.include_router(
    teacher_preferences.router,
    dependencies=[Depends(require_teacher_or_admin)],
)
