from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from codeforces_search_engine.config import settings
from collections.abc import AsyncGenerator
from sqlalchemy.orm import DeclarativeBase

engine = create_async_engine(settings.DATABASE_URL, pool_pre_ping=True)

AsyncSessionLocal = async_sessionmaker(
    bind=engine, class_=AsyncSession, expire_on_commit=False
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        yield session


class Base(DeclarativeBase):
    pass
