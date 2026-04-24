
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text, MetaData, Table, Column, String, Integer, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
import uuid


async def create_tables():
    url = "postgresql+asyncpg://postgres:123456@localhost:5432/postgres"
    engine = create_async_engine(url, echo=True)

    metadata = MetaData()

    # Таблица authors
    Table(
        'authors', metadata,
        Column('id', UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        Column('name', String(100), nullable=False),
        Column('biography', String(500), nullable=True),
        Column('birth_date', String(50), nullable=True),
        Column('created_at', String(50), nullable=True),
        Column('updated_at', String(50), nullable=True)
    )

    # Таблица books
    Table(
        'books', metadata,
        Column('id', UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        Column('title', String(200), nullable=False),
        Column('description', String(500), nullable=True),
        Column('year', Integer, nullable=True),
        Column('author_id', UUID(as_uuid=True), ForeignKey('authors.id', ondelete='CASCADE'), nullable=False)
    )

    async with engine.begin() as conn:
        await conn.run_sync(metadata.create_all)
        print("✅ Таблицы успешно созданы!")

        # Проверим созданные таблицы
        result = await conn.execute(text("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
        """))
        tables = result.fetchall()
        print("\nСозданные таблицы:")
        for table in tables:
            print(f"  - {table[0]}")

    await engine.dispose()
    print("\n🎉 Готово! Теперь можно запускать сервер.")


if __name__ == "__main__":
    asyncio.run(create_tables())