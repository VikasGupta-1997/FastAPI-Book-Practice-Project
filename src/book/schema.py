from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from datetime import datetime
from typing import List

class BookModel(BaseModel):
    title: str
    description: Optional[str]
    page_count: int
    user_id: UUID
    
# Tag model for response
class ReadTag(BaseModel):
    uid: UUID
    name: str
    description: Optional[str]

    class Config:
        orm_mode = True 
    
class ReadBook(BookModel):
    id: int
    created_at: datetime
    updated_at: datetime
    tags: List[ReadTag] = []  # ✅ include tags here

    class Config:
        orm_mode = True
    
class UpdateBook(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    page_count: Optional[int] = None
    
class DeleteBooksRequest(BaseModel):
    ids: List[int]
    
class AssignTag(BaseModel):
    book_id: int
    tag_ids: List[UUID]