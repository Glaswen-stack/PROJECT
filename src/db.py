from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from typing import AsyncGenerator

from src.config import settings

try:
    from src.models import Base
except ImportError:
    from src.models.base import Base


engine = create_async_engine(
    str(settings.postgres_url),
    echo=True,
    pool_pre_ping=True,
)

AsyncSessionLocal = sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db():
    """Создаёт таблицы, если они не существуют."""
    # Убедитесь, что все модели импортированы до вызова create_all
    from src.author.models import AuthorModel
    from src.book.models import BookModel

    async with engine.begin() as conn:
        # Этот метод создаст только отсутствующие таблицы
        await conn.run_sync(Base.metadata.create_all)
    print("Database initialized (tables created if not exists).")