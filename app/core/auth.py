from datetime import timedelta
from fastapi import HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from ..core.database import get_db
from ..core.security import create_access_token, verify_token
from ..core.config import settings
from ..crud.user import authenticate_user, get_user_by_email
from ..schemas.auth import Token


security = HTTPBearer()


async def login_for_access_token(db: AsyncSession, email: str, password: str) -> Token:
    user = await authenticate_user(db, email, password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=settings.access_token_expire_minutes)
    access_token = create_access_token(
        data={"sub": user.email, "organization_id": user.organization_id},
        expires_delta=access_token_expires,
    )
    return {"access_token": access_token, "token_type": "bearer"}


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db),
):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    payload = verify_token(credentials.credentials)
    if payload is None:
        raise credentials_exception

    email: str = payload.get("sub")
    organization_id: int = payload.get("organization_id")

    if email is None or organization_id is None:
        raise credentials_exception

    user = await get_user_by_email(db, email=email)
    if user is None:
        raise credentials_exception

    # Set the organization context for RLS (using LOCAL to ensure it only applies to this transaction)
    await db.execute(text(f"SET LOCAL app.current_organization_id = {organization_id}"))

    # Debug: verify the setting was applied
    result = await db.execute(
        text("SELECT current_setting('app.current_organization_id')")
    )
    current_org = result.scalar()
    print(
        f"DEBUG: Set organization context to {organization_id}, current setting: {current_org}"
    )

    return user
