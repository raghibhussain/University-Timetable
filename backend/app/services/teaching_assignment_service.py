
from sqlalchemy.orm import Session

from backend.app.models.teaching_assignment import TeachingAssignment


def get_teaching_assignments(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    teacher_id: int | None = None,
    course_offering_id: int | None = None,
    role: str | None = None,
    is_active: bool | None = None
):
    query = db.query(TeachingAssignment)

    if teacher_id is not None:
        query = query.filter(
            TeachingAssignment.teacher_id == teacher_id
        )

    if course_offering_id is not None:
        query = query.filter(
            TeachingAssignment.course_offering_id == course_offering_id
        )

    if role is not None:
        query = query.filter(TeachingAssignment.role == role)

    if is_active is not None:
        query = query.filter(
            TeachingAssignment.is_active == is_active
        )

    return query.order_by(
        TeachingAssignment.id
    ).offset(skip).limit(limit).all()


def get_teaching_assignment(db: Session, assignment_id: int):
    return db.query(TeachingAssignment).filter(
        TeachingAssignment.id == assignment_id
    ).first()


def create_teaching_assignment(db: Session, assignment_data: dict):
    assignment = TeachingAssignment(**assignment_data)
    db.add(assignment)
    db.commit()
    db.refresh(assignment)
    return assignment


def update_teaching_assignment(
    db: Session,
    assignment: TeachingAssignment,
    update_data: dict
):
    for key, value in update_data.items():
        setattr(assignment, key, value)

    db.commit()
    db.refresh(assignment)
    return assignment


def delete_teaching_assignment(
    db: Session,
    assignment: TeachingAssignment
):
    db.delete(assignment)
    db.commit()
