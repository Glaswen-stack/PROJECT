import sqlalchemy as sa
from sqlalchemy.orm import declarative_base
from typing import Optional

metadata = sa.MetaData()

class BaseServiceModel:
    @classmethod
    def on_conflict_constraint(cls) -> Optional[tuple]:
        return None

Base = declarative_base(metadata=metadata, cls=BaseServiceModel)