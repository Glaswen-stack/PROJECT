
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text


async def test():

    url = "postgresql+asyncpg://postgres:123456@localhost:5432/postgres"

    print(f"Connecting to: {url}")

    engine = create_async_engine(url, echo=True)

    try:
        async with engine.connect() as conn:
            result = await conn.execute(text("SELECT 1"))
            print("✅ Database connection successful!")
            print(f"Result: {result.scalar()}")

            # Проверяем наличие таблицы authors
            result = await conn.execute(text("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_name = 'authors'
                )
            """))
            table_exists = result.scalar()
            print(f"Table 'authors' exists: {table_exists}")

    except Exception as e:
        print(f"❌ Database error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(test())