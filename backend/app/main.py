
from fastapi import FastAPI

app = FastAPI(
    title="University Timetable Management System",
    description="University-wide intelligent timetable management API",
    version="1.0.0"
)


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
