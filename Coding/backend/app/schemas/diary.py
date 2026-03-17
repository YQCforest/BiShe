from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class DiaryBase(BaseModel):
    Title: str
    Content: str
    Data: datetime

class DiaryCreate(DiaryBase):
    pass

class DiaryUpdate(BaseModel):
    Title: Optional[str] = None
    Content: Optional[str] = None
    Data: Optional[datetime] = None

class Diary(DiaryBase):
    dID: int
    ID: int
    processing_status: str = "pending"
    processing_error: Optional[str] = None

    class Config:
        from_attributes = True

class DiaryStatus(BaseModel):
    """Response model for diary processing status"""
    dID: int
    processing_status: str
    processing_error: Optional[str] = None
