from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.config.settings import get_settings

settings = get_settings()

engine: AsyncEngine = create_async_engine(settings.POSTGRES_URL, echo=settings.DEBUG, future=True)

AsyncSessionLocal = async_sessionmaker(bind=engine, expire_on_commit=False, class_=AsyncSession)


class Base(DeclarativeBase):
    """Base class every SQLAlchemy model inherits from. Models themselves
    are added in Milestone 4 -- this file only wires up the connection.
    """


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency that yields a request-scoped session and treats
    the whole request as one unit of work: commit if the endpoint completed
    without raising, roll back otherwise. Repositories only flush, never
    commit -- this is the one place a transaction boundary is decided, so
    services don't need to remember to call commit() themselves.
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
