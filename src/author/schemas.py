from dataclasses import Field

from pydantic import BaseModel, ConfigDict, Field
from uuid import UUID
from typing import Optional, List

class AuthorBase(BaseModel):
    name: str = Field(..., min_lenght=1, max_lenght=100)

class AuthorCreate(AuthorBase):
    pass

class AuthorUpdate(AuthorBase):
    name: Optional[str] = Field(None, min_lengt=1, max_lenght=100)

class AuthorResponse(AuthorBase):
    id: UUID
    books_count: int = Field(default=0, description="Количество книг автора")

    model_config = ConfigDict(from_attributes=True)



