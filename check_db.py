# check_db.py
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text


async def check():
    url = "postgresql+asyncpg://postgres:123456@localhost:5434/postgres"
    print(f"Подключение к: {url}")

    engine = create_async_engine(url, echo=True)
    try:
        async with engine.connect() as conn:
            result = await conn.execute(text("SELECT 1"))
            print("✅ Подключение успешно!")
            print(f"Результат: {result.scalar()}")
    except Exception as e:
        print(f"❌ Ошибка: {e}")
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(check())