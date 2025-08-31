from pydantic import BaseModel, constr, EmailStr
from typing import Optional
from uuid import UUID


class BaseUser(BaseModel):
    first_name: str
    last_name: str
    username: str
    email: EmailStr


class CreateUser(BaseUser):
    password: str
    role: Optional[list[str]] = ["user"]


class ReadUser(BaseUser):
    uid: UUID
    role: list[str]
    is_verified: bool

    class Config:
        from_attributes = True
        
class LoginUser(BaseModel):
    email: str
    password: str
    
class ImageOut(BaseModel):
    image_path: str
    image_url: str