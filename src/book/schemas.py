from pydantic import BaseModel, ConfigDict, Field
from uuid import UUID
from typing import Optional

class BookBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)

class BookCreate(BookBase):
    author_id: UUID

class BookUpdate(BookBase):
    title : Optional[str] = Field(None, min_length=1, max_length=200)
    author_id: Optional[UUID] = None

class BookResponse(BookBase):
    id: UUID
    author_id: UUID

    model_config = ConfigDict(from_attributes=True)
