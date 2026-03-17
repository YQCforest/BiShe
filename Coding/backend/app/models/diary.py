from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.sql import func
from app.core.database import Base

class Diary(Base):
    __tablename__ = "Diary"

    dID = Column(Integer, primary_key=True, index=True, autoincrement=True)
    ID = Column(Integer, ForeignKey("User.ID"), nullable=False)
    Title = Column(String(255), nullable=False)
    Content = Column(String(10000), nullable=False) # Long text for content
    Data = Column(DateTime, nullable=False, default=func.now())
    
    # Processing status for progress tracking
    # Values: pending, analyzing, geocoding, done, failed
    processing_status = Column(String(20), nullable=False, default="pending")
    processing_error = Column(String(500), nullable=True)
