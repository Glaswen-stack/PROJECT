import sqlalchemy as sa
from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from uuid import UUID, uuid4
from typing import Optional

from src.models import Base

class BookModel(Base):
    __tablename__ = 'books'
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    title: Mapped[str] = mapped_column(sa.String(200), nullable=False, index=True)
    author_id: Mapped[UUID] = mapped_column(
        ForeignKey('authors.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    author: Mapped["AuthorModel"] = relationship(back_populates="books")

    def __repr__(self) -> str:
        return f"<BookModel(id={self.id}, title={self.title})>"



