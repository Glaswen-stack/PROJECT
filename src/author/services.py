from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from uuid import UUID
from typing import List, Optional


from src.author.models import AuthorModel
from src.author.schemas import AuthorCreate, AuthorUpdate, AuthorResponse

class AuthorService:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, data: AuthorCreate) -> AuthorResponse:
        result = await self.session.execute(
            select(AuthorModel).where(AuthorModel.name == data.name)
        )
        if result.scalar_one_or_none():
            raise ValueError(f"Author with name {data.name} already exists")

        author = AuthorModel(name=data.name)
        self.session.add(author)
        await self.session.commit()
        await self.session.refresh(author)

        return AuthorResponse.model_validate(author)

    async def get_by_id(self, author_id: UUID) -> Optional[AuthorResponse]:
        author = await self.session.get(AuthorModel, author_id)

        if not author:
            return None
        return AuthorResponse.model_validate(author)

    async def get_all(
            self,
            skip: int = 0,
            limit: int = 100,
            name: Optional[str] = None
    ) -> List[AuthorResponse]:

        query = select(AuthorModel)

        if name:
            query = query.where(AuthorModel.name.ilike(f"%{name}%"))

        query = query.offset(skip).limit(limit).order_by(AuthorModel.name)

        results = await self.session.execute(query)
        authors = results.scalars().all()
        return [AuthorResponse.model_validate(author) for author in authors]

    async def update(
            self,
            author_id: UUID,
            data: AuthorUpdate
    ) -> Optional[AuthorResponse]:
        author = await self.session.get(AuthorModel, author_id)
        if not author:
            return None

        if data.name and data.name != author.name:
            result = await self.session.execute(select(AuthorModel).where(AuthorModel.name == data.name))
            if result.scalar_one_or_none():
                raise ValueError(f"Author with name {data.name} already exists")
            author.name = data.name

        await self.session.commit()
        await self.session.refresh(author)
        return AuthorResponse.model_validate(author)

    async def delete(self, author_id: UUID) -> bool:
        author = await self.session.get(AuthorModel, author_id)
        if not author:
            return False

        await self.session.delete(author)
        await self.session.commit()
        return True

    async def count(self, name: Optional[str] = None) -> int:
        query = select(func.count()).select_from(AuthorModel)
        if name:
            query = query.where(AuthorModel.name.ilike(f"%{name}%"))
        result = await self.session.execute(query)
        return result.scalar() or 0