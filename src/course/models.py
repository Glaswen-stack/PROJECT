import sqlalchemy as sa
from sqlalchemy.orm import DeclarativeMeta, Mapped, declarative_base, mapped_column
from uuid import UUID, uuid4

metaa = sa.MetaData()

class BaseServiceModel:
    """Базовый класс моделей сервиса"""

    @classmethod
    def on_conflict_constrain(cls) -> tuple | None:
        return None

Base = declarative_base(metadata=metaa, cls=BaseServiceModel)

class CourseModel(Base):
    __tablename__ = 'course'
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(sa.String())
