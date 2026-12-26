from sqlalchemy.orm import Session

from backend.app.models.programme_semester import ProgrammeSemester
from backend.app.schemas.programme_semester import (
    ProgrammeSemesterCreate,
    ProgrammeSemesterUpdate
)


def get_programme_semesters(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    programme_id: int | None = None
):
    query = db.query(ProgrammeSemester)

    if programme_id is not None:
        query = query.filter(
            ProgrammeSemester.programme_id == programme_id
        )

    return query.order_by(
        ProgrammeSemester.programme_id,
        ProgrammeSemester.semester_number
    ).offset(skip).limit(limit).all()


def get_programme_semester(db: Session, semester_id: int):
    return (
        db.query(ProgrammeSemester)
        .filter(ProgrammeSemester.id == semester_id)
        .first()
    )


def create_programme_semester(
    db: Session,
    semester_data: ProgrammeSemesterCreate
):
    semester = ProgrammeSemester(**semester_data.model_dump())

    db.add(semester)
    db.commit()
    db.refresh(semester)

    return semester


def update_programme_semester(
    db: Session,
    semester: ProgrammeSemester,
    semester_data: ProgrammeSemesterUpdate
):
    update_data = semester_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(semester, field, value)

    db.commit()
    db.refresh(semester)

    return semester


def delete_programme_semester(
    db: Session,
    semester: ProgrammeSemester
):
    db.delete(semester)
    db.commit()