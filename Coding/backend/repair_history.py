import asyncio
import os
import sys

# Add project root to path
sys.path.append(os.getcwd())

from app.core.database import AsyncSessionLocal
from app.models.diary import Diary
from app.models.history import History
from app.agents.nodes.insight import analyze_diary_content
from sqlalchemy import select

async def repair_diary(did: int):
    print(f"Repairing Diary {did}...")
    async with AsyncSessionLocal() as db:
        # Get Diary
        result = await db.execute(select(Diary).where(Diary.dID == did))
        diary = result.scalar_one_or_none()
        
        if not diary:
            print("Diary not found!")
            return

        print(f"Content: {diary.Content[:50]}...")
        
        # Analyze
        insight = await analyze_diary_content(diary.Content)
        
        if insight:
            print(f"Insight found: {insight}")
            history = History(
                ID=diary.ID,
                PlaceLng=insight["lng"],
                PlaceLat=insight["lat"],
                活动名称=insight["activity"]
            )
            db.add(history)
            
            # Update status
            diary.processing_status = "done"
            
            await db.commit()
            print("Successfully repaired and added History entry!")
        else:
            print("Analysis failed.")
            diary.processing_status = "failed"
            diary.processing_error = "Repair failed"
            await db.commit()

if __name__ == "__main__":
    asyncio.run(repair_diary(3))
