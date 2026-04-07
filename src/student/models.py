import sqlalchemy as sa
from sqlalchemy.orm import DeclarativeMeta, Mapped, declarative_base, mapped_column
from uuid import UUID, uuid4

metadata = sa.MetaData()

class BaseServiceModel:
    """Базовый класс моделей сервиса"""

    @classmethod
    def on_conflict_constraint(cls) -> tuple | None:
        return None

Base = declarative_base(metadata=metadata, cls=BaseServiceModel)

class StudentModel(Base):
    __tablename__ = 'student'
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(sa.String())
    age: Mapped[int] = mapped_column(sa.Integer())
    course: Mapped[int] = mapped_column(sa.Integer())