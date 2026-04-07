from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from typing import Optional, List

from src.db import get_session
from src.book.services import BookService
from src.book.schemas import BookCreate, BookUpdate, BookResponse


router = APIRouter(
    prefix="/books",
    tags=["Books"])

@router.post("/", response_model=BookResponse, status_code=201)
async def create_book(
        book_data: BookCreate,
        session: AsyncSession = Depends(get_session)
):
    service = BookService(session)
    try:
        return await service.create(book_data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/", response_model=List[BookResponse])
async def get_books(
    skip: int = Query(0, ge=0, description="Пропустить записей"),
    limit: int = Query(100, ge=1, le=200, description="Лимит записей"),
    author_id: Optional[UUID] = Query(None, description="Фильтр по ID автора"),
    title: Optional[str] = Query(None, description="Фильтр по названию"),
    session: AsyncSession = Depends(get_session)
):

    service = BookService(session)
    return await service.get_all(skip=skip, limit=limit, author_id=author_id, title=title)

@router.get("/{book_id}", response_model=BookResponse)
async def get_book(
        book_id: UUID,
        session: AsyncSession = Depends(get_session)
):
    service = BookService(session)
    book = await service.get_by_id(book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book

@router.put("/{book_id}", response_model=BookResponse)
async def update_book(
    book_id: UUID,
    book_data: BookUpdate,
    session: AsyncSession = Depends(get_session)
):
    service = BookService(session)
    try:
        book = await service.update(book_id, book_data)
        if not book:
            raise HTTPException(status_code=404, detail="Book not found")
        return book
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{book_id}", status_code=204)
async def delete_book(
    book_id: UUID,
    session: AsyncSession = Depends(get_session)
):
    service = BookService(session)
    success = await service.delete(book_id)
    if not success:
        raise HTTPException(status_code=404, detail="Book not found")
    return None



