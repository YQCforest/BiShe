from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from pydantic import BaseModel
from datetime import datetime

from app.core.database import get_db
from app.models.news import News

router = APIRouter()

class NewsSchema(BaseModel):
    id: int
    title: str
    summary: str | None
    link: str
    source: str | None
    published_at: datetime
    category: str

    class Config:
        from_attributes = True

@router.get("/", response_model=List[NewsSchema])
async def get_news(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(News).order_by(News.published_at.desc()).limit(20))
    return result.scalars().all()

@router.post("/refresh")
async def trigger_refresh(background_tasks: BackgroundTasks, db: AsyncSession = Depends(get_db)):
    from app.services.news_service import fetch_and_store_news
    background_tasks.add_task(fetch_and_store_news)
    return {"status": "triggered_background"}
