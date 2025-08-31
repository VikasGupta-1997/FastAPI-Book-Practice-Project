from sqlmodel import Field, Relationship, Column
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.dialects import postgresql as pg 
from datetime import datetime
from sqlmodel import SQLModel
from typing import Optional, List, TYPE_CHECKING
from uuid import UUID
from src.auth.model import User
from src.tags.models import BookTagLink

if TYPE_CHECKING:
    from src.tags.models import Tag

class Book(SQLModel, table=True):
    __tablename__ = "books"
    
    id:int = Field(primary_key=True, nullable=False, index=True)
    title:str = Field(unique=True)
    description: Optional[str]
    page_count: int
    user_id: UUID = Field(foreign_key="users.uid", index=True, nullable=False)
    tags: List["Tag"] = Relationship(back_populates="books", link_model=BookTagLink)
    book_tag_links: List["BookTagLink"] = Relationship(back_populates="book")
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
    def __repr__(self) -> str:
        return f"<Book {self.title}>"