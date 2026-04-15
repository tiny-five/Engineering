from typing import AsyncIterator

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from backend.shared.common.config import get_settings


settings = get_settings()

engine = create_async_engine(
    settings.database_url,
    future=True,
    pool_pre_ping=True,
)

ops_engine = create_async_engine(
    settings.ops_database_url,
    future=True,
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
OpsSessionLocal = sessionmaker(
    ops_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_db() -> AsyncIterator[AsyncSession]:
    async with SessionLocal() as session:
        yield session


async def get_ops_db() -> AsyncIterator[AsyncSession]:
    async with OpsSessionLocal() as session:
        yield session
