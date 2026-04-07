import sqlalchemy as sa
from sqlalchemy.orm import DeclarativeMeta, Mapped, declarative_base, mapped_column
from uuid import UUID, uuid4

metadata = sa.MetaData()

class BaseServiceModel:
    """"Базовый класс для моделей сервиса"""

    @classmethod
    def on_conflict_constraint(cls) -> tuple | None:
        return None

Base = declarative_base(metadata=metadata, cls=BaseServiceModel)

class ProfileModel(Base):
    __tablename__ = 'profile'
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    email: Mapped[str] = mapped_column(sa.String())