from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from ..core.database import get_db
from ..core.auth import get_current_user
from ..models.user import User
from ..schemas.base import GuestCreate, GuestResponse
from ..crud.guest import guest

router = APIRouter()


@router.post("/", response_model=GuestResponse)
async def create_guest(
    guest_in: GuestCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await guest.create(
        db=db, obj_in=guest_in, organization_id=current_user.organization_id
    )


@router.get("/", response_model=List[GuestResponse])
async def read_guests(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await guest.get_multi(db, skip=skip, limit=limit)


@router.get("/{guest_id}", response_model=GuestResponse)
async def read_guest(
    guest_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_guest = await guest.get(db, id=guest_id)
    if db_guest is None:
        raise HTTPException(status_code=404, detail="Guest not found")
    return db_guest


@router.put("/{guest_id}", response_model=GuestResponse)
async def update_guest(
    guest_id: int,
    guest_in: GuestCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_guest = await guest.get(db, id=guest_id)
    if db_guest is None:
        raise HTTPException(status_code=404, detail="Guest not found")
    return await guest.update(db, db_obj=db_guest, obj_in=guest_in)


@router.delete("/{guest_id}")
async def delete_guest(
    guest_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_guest = await guest.remove(db, id=guest_id)
    if db_guest is None:
        raise HTTPException(status_code=404, detail="Guest not found")
    return {"message": "Guest deleted successfully"}
