from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from ..core.database import get_db
from ..core.auth import login_for_access_token
from ..schemas.auth import UserLogin, Token

router = APIRouter()


@router.post("/login", response_model=Token)
async def login(user_login: UserLogin, db: AsyncSession = Depends(get_db)):
    return await login_for_access_token(db, user_login.email, user_login.password)
