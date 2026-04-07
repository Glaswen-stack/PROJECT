from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from typing import Optional

from src.db import get_session
from src.author.services import AuthorService
from src.author.schemas import AuthorCreate, AuthorUpdate, AuthorResponse

router = APIRouter(
    prefix="/authors",
    tags=["Authors"],
)
@router.post("/", response_model=AuthorResponse, status_code=201)
async def create_author(
        data: AuthorCreate,
        session: AsyncSession = Depends(get_session)
):
    service = AuthorService(session)
    try:
        return await service.create(data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/", response_model=list[AuthorResponse])
async def get_authors(
        skip: int = Query(0, ge=0, description="Количество пропускаемых записей"),
        limit: int = Query(100, ge=1, le=200, description="Максимальное количество записей"),
        name: Optional[str] = Query(None, description="Фильтр по имени"),
        session: AsyncSession = Depends(get_session)
):
    service = AuthorService(session)
    authors = await service.get_all(skip=skip, limit=limit, name=name)
    return authors

@router.get("/{author_id}", response_model=AuthorResponse)
async def get_author(
        author_id: UUID,
        session: AsyncSession = Depends(get_session)
):
    service = AuthorService(session)
    author = await service.get_by_id(author_id)
    if not author:
        raise HTTPException(status_code=404, detail="Author not found")
    return author

@router.put("/{author_id}", response_model=AuthorResponse)
async def update_author(
        author_id: UUID,
        author_data: AuthorUpdate,
        session: AsyncSession = Depends(get_session)
):
    service = AuthorService(session)
    try:
        author = await service.update(author_id, author_data)
        if not author:
            raise HTTPException(status_code=404, detail="Author not found")
        return author
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/{author_id}", status_code=204)
async def delete_author(
        author_id: UUID,
        session: AsyncSession = Depends(get_session)
):
    service = AuthorService(session)
    success = await service.delete(author_id)

    if not success:
        raise HTTPException(status_code=404, detail="Author not found")
    return None

