from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
import asyncio
from app.core.database import get_db
from app.api.v1.deps import get_current_user_id
from app.models.history import History
from app.schemas.history import History as HistorySchema
from app.mcp.tools.amap import amap_regeo

router = APIRouter()

@router.get("/", response_model=List[HistorySchema])
async def list_history(
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """
    Fetch all analyzed travel history points from the 'History' table.
    """
    result = await db.execute(
        select(History).where(History.ID == user_id)
    )
    history_items = result.scalars().all()

    async def enrich_item(item):
        # Convert DB model to Pydantic Schema
        # Using model_validate for Pydantic v2
        try:
            schema_item = HistorySchema.model_validate(item)
        except AttributeError:
            # Fallback for Pydantic v1
            schema_item = HistorySchema.from_orm(item)

        try:
            location = f"{item.PlaceLng},{item.PlaceLat}"
            regeo_res = await amap_regeo(location)
            address_component = regeo_res.get("addressComponent", {})
            
            # Try city, fallback to province, fallback to district
            city = address_component.get("city")
            if not city or isinstance(city, list):
                city = address_component.get("province")
            if not city or isinstance(city, list):
                city = address_component.get("district")
                
            if isinstance(city, str):
                schema_item.city = city
            
            # Mock date for now as it's missing in DB, or leave None
            # schema_item.date = datetime.now().isoformat() 
        except Exception as e:
            print(f"Error enriching history item: {e}")
        return schema_item

    if history_items:
        return await asyncio.gather(*[enrich_item(item) for item in history_items])
    
    return []
