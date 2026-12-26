from sqlalchemy.orm import Session

from backend.app.models.programme import Programme
from backend.app.schemas.programme import ProgrammeCreate, ProgrammeUpdate


def get_programmes(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    department_id: int | None = None
):
    query = db.query(Programme)

    if department_id is not None:
        query = query.filter(Programme.department_id == department_id)

    return query.offset(skip).limit(limit).all()


def get_programme(db: Session, programme_id: int):
    return (
        db.query(Programme)
        .filter(Programme.id == programme_id)
        .first()
    )


def create_programme(db: Session, programme_data: ProgrammeCreate):
    programme = Programme(**programme_data.model_dump())

    db.add(programme)
    db.commit()
    db.refresh(programme)

    return programme


def update_programme(
    db: Session,
    programme: Programme,
    programme_data: ProgrammeUpdate
):
    update_data = programme_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(programme, field, value)

    db.commit()
    db.refresh(programme)

    return programme


def delete_programme(db: Session, programme: Programme):
    db.delete(programme)
    db.commit()