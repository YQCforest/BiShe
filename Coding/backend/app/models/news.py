from sqlalchemy import Column, Integer, String, DateTime, Text
from datetime import datetime
from app.core.database import Base

class News(Base):
    __tablename__ = "news"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    summary = Column(Text, nullable=True)
    link = Column(String(500), nullable=False)
    source = Column(String(100), nullable=True)
    published_at = Column(DateTime, default=datetime.utcnow)
    category = Column(String(50), default="tourism") # tourism or ai
    created_at = Column(DateTime, default=datetime.utcnow)
