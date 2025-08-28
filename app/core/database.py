from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import text
from .config import settings

engine = create_async_engine(settings.database_url)
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


class RLSSession:
    def __init__(self, session: AsyncSession, organization_id: int = None):
        self.session = session
        self.organization_id = organization_id

    async def set_organization_context(self, organization_id: int):
        if organization_id:
            await self.session.execute(
                text(f"SET LOCAL app.current_organization_id = {organization_id}")
            )
            self.organization_id = organization_id

    def __getattr__(self, name):
        return getattr(self.session, name)


async def get_db() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        yield session
