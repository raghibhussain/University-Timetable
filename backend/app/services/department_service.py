from sqlalchemy.orm import Session

from backend.app.models.department import Department
from backend.app.schemas.department import DepartmentCreate, DepartmentUpdate


def get_departments(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    faculty_id: int | None = None
):
    query = db.query(Department)

    if faculty_id is not None:
        query = query.filter(Department.faculty_id == faculty_id)

    return query.offset(skip).limit(limit).all()


def get_department(db: Session, department_id: int):
    return (
        db.query(Department)
        .filter(Department.id == department_id)
        .first()
    )


def create_department(db: Session, department_data: DepartmentCreate):
    department = Department(**department_data.model_dump())

    db.add(department)
    db.commit()
    db.refresh(department)

    return department


def update_department(
    db: Session,
    department: Department,
    department_data: DepartmentUpdate
):
    update_data = department_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(department, field, value)

    db.commit()
    db.refresh(department)

    return department


def delete_department(db: Session, department: Department):
    db.delete(department)
    db.commit()