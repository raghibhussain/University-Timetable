from sqlalchemy.orm import Session

from backend.app.models.student import Student
from backend.app.schemas.student import StudentCreate, StudentUpdate


def get_students(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    cohort_id: int | None = None
):
    query = db.query(Student)

    if cohort_id is not None:
        query = query.filter(Student.cohort_id == cohort_id)

    return query.offset(skip).limit(limit).all()


def get_student(db: Session, student_id: int):
    return db.query(Student).filter(Student.id == student_id).first()


def create_student(db: Session, student_data: StudentCreate):
    student = Student(**student_data.model_dump())

    db.add(student)
    db.commit()
    db.refresh(student)

    return student


def update_student(
    db: Session,
    student: Student,
    student_data: StudentUpdate
):
    for field, value in student_data.model_dump(exclude_unset=True).items():
        setattr(student, field, value)

    db.commit()
    db.refresh(student)

    return student


def delete_student(db: Session, student: Student):
    db.delete(student)
    db.commit()