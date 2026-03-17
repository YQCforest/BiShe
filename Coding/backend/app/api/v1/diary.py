from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete
from typing import List
import logging
from app.core.database import get_db
from app.api.v1.deps import get_current_user_id
from app.models.diary import Diary
from app.models.history import History
from app.schemas.diary import DiaryCreate, DiaryUpdate, Diary as DiarySchema, DiaryStatus
from app.agents.nodes.insight import analyze_diary_content

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/", response_model=List[DiarySchema])
async def list_diaries(
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Diary).where(Diary.ID == user_id).order_by(Diary.Data.desc())
    )
    return result.scalars().all()

@router.get("/{dID}/status", response_model=DiaryStatus)
async def get_diary_status(
    dID: int,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """Get processing status of a diary entry"""
    result = await db.execute(
        select(Diary).where(Diary.dID == dID, Diary.ID == user_id)
    )
    diary = result.scalar_one_or_none()
    if not diary:
        raise HTTPException(status_code=404, detail="Diary not found")
    return DiaryStatus(
        dID=diary.dID,
        processing_status=diary.processing_status,
        processing_error=diary.processing_error
    )

@router.post("/", response_model=DiarySchema)
async def create_diary(
    diary_in: DiaryCreate,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    new_diary = Diary(
        ID=user_id,
        Title=diary_in.Title,
        Content=diary_in.Content,
        Data=diary_in.Data,
        processing_status="pending"
    )
    db.add(new_diary)
    await db.commit()
    await db.refresh(new_diary)
    
    # Background Insight Analysis (6th Agent) with status tracking
    logger.info(f"[DiaryAPI] Starting insight analysis for diary dID={new_diary.dID}")
    try:
        # Step 1: Update status to analyzing
        new_diary.processing_status = "analyzing"
        await db.commit()
        
        insight = await analyze_diary_content(new_diary.Content)
        
        if insight:
            # Step 2: Update status to geocoding
            new_diary.processing_status = "geocoding"
            await db.commit()
            
            logger.info(f"[DiaryAPI] Insight analysis SUCCESS: {insight}")
            history_entry = History(
                ID=user_id,
                PlaceLng=insight["lng"],
                PlaceLat=insight["lat"],
                活动名称=insight["activity"]
            )
            db.add(history_entry)
            
            # Step 3: Mark as done
            new_diary.processing_status = "done"
            await db.commit()
            logger.info(f"[DiaryAPI] History entry created for diary dID={new_diary.dID}")
        else:
            new_diary.processing_status = "failed"
            new_diary.processing_error = "Insight analysis returned no result"
            await db.commit()
            logger.warning(f"[DiaryAPI] Insight analysis returned None for diary dID={new_diary.dID}")
    except Exception as e:
        new_diary.processing_status = "failed"
        new_diary.processing_error = str(e)[:500]
        await db.commit()
        logger.error(f"[DiaryAPI] Exception during insight analysis: {e}")
        
    await db.refresh(new_diary)
    return new_diary

@router.put("/{dID}", response_model=DiarySchema)
async def update_diary(
    dID: int,
    diary_in: DiaryUpdate,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    # Check ownership
    result = await db.execute(
        select(Diary).where(Diary.dID == dID, Diary.ID == user_id)
    )
    diary = result.scalar_one_or_none()
    if not diary:
        raise HTTPException(status_code=404, detail="Diary not found or access denied")
    
    update_data = diary_in.dict(exclude_unset=True)
    if not update_data:
        return diary

    await db.execute(
        update(Diary).where(Diary.dID == dID).values(**update_data)
    )
    await db.commit()
    await db.refresh(diary)
    return diary

@router.delete("/{dID}")
async def delete_diary(
    dID: int,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    # Check ownership
    result = await db.execute(
        select(Diary).where(Diary.dID == dID, Diary.ID == user_id)
    )
    diary = result.scalar_one_or_none()
    if not diary:
        raise HTTPException(status_code=404, detail="Diary not found or access denied")
    
    await db.delete(diary)
    await db.commit()
    return {"message": "Success"}
