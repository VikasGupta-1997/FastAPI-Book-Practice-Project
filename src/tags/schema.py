from pydantic import BaseModel
from typing import Optional
from uuid import UUID

class CreateTag(BaseModel):
    name: str
    description: Optional[str] = None

class ReadTag(BaseModel):
    uid: UUID
    name: str
    description: Optional[str] = None
    class Config:
        orm_mode = True