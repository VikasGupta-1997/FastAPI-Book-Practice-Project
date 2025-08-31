from sqlmodel import SQLModel, Field, Relationship, Column, String
from uuid import UUID, uuid4
from typing import Optional, TYPE_CHECKING
from datetime import datetime, timedelta
from sqlalchemy import UniqueConstraint
from typing import List

if TYPE_CHECKING:
    from src.book.models import Book
    
class BookTagLink(SQLModel, table=True):
    __tablename__ = "book_tag_links"
    id:int = Field(primary_key=True, nullable=False, index=True)
    book_id: int = Field(foreign_key="books.id")
    tag_id: UUID = Field(foreign_key="tags.uid")

    # Relationships
    book: "Book" = Relationship(back_populates="book_tag_links")
    tag: "Tag" = Relationship(back_populates="book_tag_links")


class Tag(SQLModel, table=True):
    __tablename__ = "tags"
    
    uid: UUID = Field(
        default_factory=uuid4,
        primary_key=True, 
        index=True,
        nullable=False
    )
    name: str = Field(
        sa_column=Column(String(50), nullable=False, unique=True, index=True)
    )
    description: Optional[str]
    books: List["Book"] = Relationship(back_populates="tags", link_model=BookTagLink)
    book_tag_links: List["BookTagLink"] = Relationship(back_populates="tag")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    expires_at: datetime = Field(default_factory=lambda: datetime.utcnow() + timedelta(days=30))
    def __repr__(self) -> str:
        return f"<Tag {self.name}>"
    
