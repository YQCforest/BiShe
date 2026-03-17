from sqlalchemy import Column, Integer, String, Float, Double
from app.core.database import Base

class History(Base):
    __tablename__ = "History"

    ID = Column(Integer, primary_key=True)
    PlaceLng = Column(Double, primary_key=True)
    PlaceLat = Column(Double, primary_key=True)
    活动名称 = Column(String(120), name="活动名称", primary_key=True)
