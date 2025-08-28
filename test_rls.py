#!/usr/bin/env python3

import asyncio
import asyncpg
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import select, text
from app.models.reservation import Reservation
from app.core.config import settings


async def test_rls_directly():
    """Test RLS directly with asyncpg"""
    print("Testing RLS with asyncpg...")
    conn = await asyncpg.connect(settings.database_url.replace("+asyncpg", ""))

    # Test with org 1
    await conn.execute("SET app.current_organization_id = 1")
    count1 = await conn.fetchval("SELECT COUNT(*) FROM reservations")
    print(f"Organization 1 count: {count1}")

    # Test with org 2
    await conn.execute("SET app.current_organization_id = 2")
    count2 = await conn.fetchval("SELECT COUNT(*) FROM reservations")
    print(f"Organization 2 count: {count2}")

    await conn.close()


async def test_rls_sqlalchemy():
    """Test RLS with SQLAlchemy"""
    print("Testing RLS with SQLAlchemy...")

    engine = create_async_engine(settings.database_url)
    async_session = async_sessionmaker(engine, expire_on_commit=False)

    async with async_session() as session:
        # Test with org 1
        await session.execute(text("SET app.current_organization_id = 1"))
        result1 = await session.execute(select(Reservation))
        count1 = len(result1.scalars().all())
        print(f"SQLAlchemy Organization 1 count: {count1}")

        # Test with org 2
        await session.execute(text("SET app.current_organization_id = 2"))
        result2 = await session.execute(select(Reservation))
        count2 = len(result2.scalars().all())
        print(f"SQLAlchemy Organization 2 count: {count2}")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(test_rls_directly())
    asyncio.run(test_rls_sqlalchemy())
