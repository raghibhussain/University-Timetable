
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.schemas.room import RoomCreate, RoomUpdate, RoomResponse
from backend.app.services import room_service


router = APIRouter(prefix="/rooms", tags=["Rooms"])


@router.post(
    "/",
    response_model=RoomResponse,
    status_code=status.HTTP_201_CREATED
)
def create_room(
    room_data: RoomCreate,
    db: Session = Depends(get_db)
):
    try:
        return room_service.create_room(db, room_data.model_dump())
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="A room with this building and room number already exists, or room data violates a database constraint."
        )


@router.get("/", response_model=list[RoomResponse])
def get_rooms(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    building: str | None = None,
    room_type: str | None = None,
    is_active: bool | None = None,
    db: Session = Depends(get_db)
):
    return room_service.get_rooms(
        db,
        skip=skip,
        limit=limit,
        building=building,
        room_type=room_type,
        is_active=is_active
    )


@router.get("/{room_id}", response_model=RoomResponse)
def get_room(room_id: int, db: Session = Depends(get_db)):
    room = room_service.get_room(db, room_id)

    if not room:
        raise HTTPException(status_code=404, detail="Room not found")

    return room


@router.patch("/{room_id}", response_model=RoomResponse)
def update_room(
    room_id: int,
    room_data: RoomUpdate,
    db: Session = Depends(get_db)
):
    room = room_service.get_room(db, room_id)

    if not room:
        raise HTTPException(status_code=404, detail="Room not found")

    update_data = room_data.model_dump(exclude_unset=True)

    try:
        return room_service.update_room(db, room, update_data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Room update conflicts with an existing room or database constraint."
        )


@router.delete("/{room_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_room(room_id: int, db: Session = Depends(get_db)):
    room = room_service.get_room(db, room_id)

    if not room:
        raise HTTPException(status_code=404, detail="Room not found")

    try:
        room_service.delete_room(db, room)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Room cannot be deleted because related records exist."
        )
