from pydantic import BaseModel, Field

class HistoryBase(BaseModel):
    PlaceLng: float
    PlaceLat: float
    ActivityName: str = Field(..., alias="活动名称")

    class Config:
        populate_by_name = True

class History(HistoryBase):
    ID: int
    city: str | None = None
    date: str | None = None

    class Config:
        from_attributes = True
        populate_by_name = True
