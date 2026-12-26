from sqlalchemy.orm import Session

from backend.app.models.faculty import Faculty
from backend.app.schemas.faculty import FacultyCreate, FacultyUpdate


def get_faculties(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Faculty).offset(skip).limit(limit).all()


def get_faculty(db: Session, faculty_id: int):
    return db.query(Faculty).filter(Faculty.id == faculty_id).first()


def create_faculty(db: Session, faculty_data: FacultyCreate):
    faculty = Faculty(**faculty_data.model_dump())

    db.add(faculty)
    db.commit()
    db.refresh(faculty)

    return faculty


def update_faculty(
    db: Session,
    faculty: Faculty,
    faculty_data: FacultyUpdate
):
    update_data = faculty_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(faculty, field, value)

    db.commit()
    db.refresh(faculty)

    return faculty


def delete_faculty(db: Session, faculty: Faculty):
    db.delete(faculty)
    db.commit()