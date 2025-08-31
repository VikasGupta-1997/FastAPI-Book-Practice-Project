from sqlmodel import Field, Column
from datetime import datetime
from sqlalchemy.dialects import postgresql as pg
from sqlalchemy.sql import func
from sqlalchemy.orm import declared_attr

class TimestampMixin:
    created_at: datetime = Field(
        sa_column=Column(
            pg.TIMESTAMP(timezone=True),
            nullable=False,
            server_default=func.now()
        )
    )
    updated_at: datetime = Field(
        sa_column=Column(
            pg.TIMESTAMP(timezone=True),
            nullable=False,
            server_default=func.now(),
            onupdate=func.now()
        )
    )
