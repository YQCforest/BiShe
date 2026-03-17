from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class UserBase(BaseModel):
    Name: str
    bio: Optional[str] = None
    avatar: Optional[str] = "1.png"

class UserUpdate(BaseModel):
    Name: Optional[str] = None
    bio: Optional[str] = None
    avatar: Optional[str] = None

class UserOut(UserBase):
    ID: int
    等级: int
    registered_at: Optional[datetime] = None

    class Config:
        from_attributes = True
