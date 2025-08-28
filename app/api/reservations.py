from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from ..core.database import get_db
from ..core.auth import get_current_user
from ..models.user import User
from ..schemas.base import ReservationCreate, ReservationResponse
from ..crud.reservation import reservation

router = APIRouter()


@router.post("/", response_model=ReservationResponse)
async def create_reservation(
    reservation_in: ReservationCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await reservation.create(
        db=db, obj_in=reservation_in, organization_id=current_user.organization_id
    )


@router.get("/", response_model=List[ReservationResponse])
async def read_reservations(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await reservation.get_multi(db, skip=skip, limit=limit)


@router.get("/{reservation_id}", response_model=ReservationResponse)
async def read_reservation(
    reservation_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_reservation = await reservation.get(db, id=reservation_id)
    if db_reservation is None:
        raise HTTPException(status_code=404, detail="Reservation not found")
    return db_reservation


@router.put("/{reservation_id}", response_model=ReservationResponse)
async def update_reservation(
    reservation_id: int,
    reservation_in: ReservationCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_reservation = await reservation.get(db, id=reservation_id)
    if db_reservation is None:
        raise HTTPException(status_code=404, detail="Reservation not found")
    return await reservation.update(db, db_obj=db_reservation, obj_in=reservation_in)


@router.delete("/{reservation_id}")
async def delete_reservation(
    reservation_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_reservation = await reservation.remove(db, id=reservation_id)
    if db_reservation is None:
        raise HTTPException(status_code=404, detail="Reservation not found")
    return {"message": "Reservation deleted successfully"}
