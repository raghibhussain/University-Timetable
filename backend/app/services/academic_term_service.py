from sqlalchemy.orm import Session

from backend.app.models.academic_term import AcademicTerm
from backend.app.schemas.academic_term import (
    AcademicTermCreate,
    AcademicTermUpdate
)


def get_academic_terms(db: Session, skip: int = 0, limit: int = 100):
    return (
        db.query(AcademicTerm)
        .offset(skip)
        .limit(limit)
        .all()
    )


def get_academic_term(db: Session, term_id: int):
    return (
        db.query(AcademicTerm)
        .filter(AcademicTerm.id == term_id)
        .first()
    )


def create_academic_term(db: Session, term_data: AcademicTermCreate):
    term = AcademicTerm(**term_data.model_dump())

    db.add(term)
    db.commit()
    db.refresh(term)

    return term


def update_academic_term(
    db: Session,
    term: AcademicTerm,
    term_data: AcademicTermUpdate
):
    update_data = term_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(term, field, value)

    db.commit()
    db.refresh(term)

    return term


def delete_academic_term(db: Session, term: AcademicTerm):
    db.delete(term)
    db.commit()