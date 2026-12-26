from fastapi import FastAPI

from backend.app.api.v1.router import api_router

app = FastAPI(
    title="University Timetable Management System",
    description="University-wide intelligent timetable management API",
    version="1.0.0"
)

app.include_router(api_router, prefix="/api/v1")


@app.get("/")
def home():
    return {
        "message": "University Timetable Management System API",
        "status": "Running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }