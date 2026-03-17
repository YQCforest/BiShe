from sqlalchemy import Column, Integer, String, CHAR, DateTime
from sqlalchemy.sql import func
from app.core.database import Base

class User(Base):
    __tablename__ = "User"

    ID = Column(Integer, primary_key=True, index=True) # Account/ID
    Name = Column(CHAR(20), nullable=False)
    password = Column(String(255), nullable=False)
    等级 = Column(Integer, nullable=False, default=0)
    bio = Column(String(255), nullable=True)
    avatar = Column(String(255), nullable=True, default='1.png')
    registered_at = Column(DateTime, nullable=True)
