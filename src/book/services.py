from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from typing import List, Optional


from src.book.models import BookModel
from src.author.models import AuthorModel
from src.book.schemas import BookCreate, BookUpdate, BookResponse
from loguru import logger


class BookService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, book_data: BookCreate) -> BookResponse:
        author = await self.session.get(AuthorModel, book_data.author_id)
        logger.info(f"{author=}")
        if not author:
            raise ValueError(f"Author with id {book_data.author_id} not found")
        result = await self.session.execute(
            select(BookModel).where(BookModel.title == book_data.title)
        )
        if result.scalar_one_or_none():
            raise ValueError("Книга с таким названием уже существует")

        book = BookModel(
            title=book_data.title,
            author_id=author.id
        )
        self.session.add(book)
        await self.session.commit()
        await self.session.refresh(book)

        return BookResponse.model_validate(book)

    async def get_by_id(self, book_id: UUID) -> Optional[BookResponse]:
        book = await self.session.get(BookModel, book_id)
        if not book:
            return None
        return BookResponse.model_validate(book)

    async def get_all(
            self,
            skip: int = 0,
            limit: int = 100,
            author_id: Optional[UUID] = None,
            title: Optional[str] = None
    ) -> List[BookResponse]:
        query = select(BookModel)
        if author_id:
            query = query.where(BookModel.author_id == author_id)
        if title:
            query = query.where(BookModel.title.ilike(f"%{title}%"))
        query = query.offset(skip).limit(limit).order_by(BookModel.title)

        result = await self.session.execute(query)
        books = result.scalars().all()
        return [BookResponse.model_validate(book) for book in books]

    async def update(
            self,
            book_id: UUID,
            book_data: BookUpdate
    ) -> Optional[BookResponse]:
        book = await self.session.get(BookModel, book_id)
        if not book:
            return None

        if book_data.author_id is not None and book_data.author_id != book.author_id:
            author = await self.session.get(AuthorModel, book_data.author_id)
            if not author:
                raise ValueError(f"Author with id {book_data.author_id} not found")
            book.author_id = book_data.author_id

        if book_data.title is not None and book_data.title != book.title:

            result = await self.session.execute(
                select(BookModel).where(BookModel.title == book_data.title)
            )
            if result.scalar_one_or_none():
                raise ValueError("Книга с таким названием уже существует")
            book.title = book_data.title

        await self.session.commit()
        await self.session.refresh(book)
        return BookResponse.model_validate(book)

    async def delete(self, book_id: UUID) -> bool:
        book = await self.session.get(BookModel, book_id)
        if not book:
            return False

        await self.session.delete(book)
        await self.session.commit()
        return True

    async def count(self, author_id: Optional[UUID] = None) -> int:
        query = select(func.count()).select_from(BookModel)
        if author_id:
            query = query.where(BookModel.author_id == author_id)
        result = await self.session.execute(query)
        return result.scalar() or 0



















