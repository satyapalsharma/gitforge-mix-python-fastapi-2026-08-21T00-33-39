from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.config import settings


engine = create_async_engine(settings.DATABASE_URL, echo=False, future=True)


async def get_session() -> AsyncSession:
    async with AsyncSession(engine) as session:
        yield session


class Base(DeclarativeBase):
    pass
