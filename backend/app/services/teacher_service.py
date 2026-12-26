
from sqlalchemy.orm import Session

from backend.app.models.teacher import Teacher


def get_teachers(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    department_id: int | None = None,
    is_active: bool | None = None
):
    query = db.query(Teacher)

    if department_id is not None:
        query = query.filter(Teacher.department_id == department_id)

    if is_active is not None:
        query = query.filter(Teacher.is_active == is_active)

    return (
        query.order_by(Teacher.id)
        .offset(skip)
        .limit(limit)
        .all()
    )


def get_teacher(db: Session, teacher_id: int):
    return db.query(Teacher).filter(Teacher.id == teacher_id).first()


def create_teacher(db: Session, teacher_data: dict):
    teacher = Teacher(**teacher_data)
    db.add(teacher)
    db.commit()
    db.refresh(teacher)
    return teacher


def update_teacher(db: Session, teacher: Teacher, update_data: dict):
    for key, value in update_data.items():
        setattr(teacher, key, value)

    db.commit()
    db.refresh(teacher)
    return teacher


def delete_teacher(db: Session, teacher: Teacher):
    db.delete(teacher)
    db.commit()
