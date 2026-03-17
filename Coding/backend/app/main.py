from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1 import chat, auth, diary, history, user, news
from app.core.logger import get_logger
from app.core.database import engine, Base
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from app.services.news_service import fetch_and_store_news

app = FastAPI(title="Intelligent Tourism Planning System")

# Initialize logger
app_logger = get_logger(__name__)

# CORS config...
origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

scheduler = AsyncIOScheduler()

@app.on_event("startup")
async def startup_event():
    app_logger.info("Intelligent Tourism Planning System BACKEND is starting up...")
    
    # Create tables
    async with engine.begin() as conn:
        # Import models to ensure they are registered with Base
        from app.models.news import News
        await conn.run_sync(Base.metadata.create_all)
        
    # Start Scheduler
    scheduler.add_job(fetch_and_store_news, 'cron', hour=8, minute=0)
    scheduler.start()
    app_logger.info("Scheduler started. Daily news fetch scheduled for 8:00 AM.")
    
    # Check if news exists, if not, fetch it. If exists, do nothing on startup.
    # This prevents re-fetching every time backend restarts, unless DB is empty.
    async with engine.begin() as conn:
        from app.models.news import News
        from sqlalchemy import select
        from app.core.database import AsyncSessionLocal
        
        async with AsyncSessionLocal() as db:
            result = await db.execute(select(News).limit(1))
            first_news = result.scalars().first()
            if not first_news:
                app_logger.info("No news found in DB. Triggering initial fetch...")
                import asyncio
                asyncio.create_task(fetch_and_store_news())
            else:
                app_logger.info("News already exists in DB. Skipping startup fetch.")

@app.on_event("shutdown")
async def shutdown_event():
    app_logger.info("Shutting down backend services...")
    scheduler.shutdown()

app.include_router(chat.router, prefix="/api/v1", tags=["chat"])
app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(diary.router, prefix="/api/v1/diaries", tags=["diaries"])
app.include_router(history.router, prefix="/api/v1/history", tags=["history"])
app.include_router(user.router, prefix="/api/v1/user", tags=["user"])
app.include_router(news.router, prefix="/api/v1/news", tags=["news"])

@app.get("/")
def read_root():
    app_logger.info("Root endpoint accessed")
    return {"message": "Welcome to Intelligent Tourism Planning System API"}
