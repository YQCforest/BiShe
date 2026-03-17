from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from app.core.database import get_db
from app.models.user import User
from app.schemas.user import UserOut, UserUpdate
from app.api.v1.deps import get_current_user_id

router = APIRouter()

@router.get("/me", response_model=UserOut)
async def get_me(
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(User).where(User.ID == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.put("/me", response_model=UserOut)
async def update_me(
    user_in: UserUpdate,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    # Prepare update data
    update_data = user_in.dict(exclude_unset=True)
    if not update_data:
        # Just return current user
        result = await db.execute(select(User).where(User.ID == user_id))
        return result.scalar_one()

    await db.execute(
        update(User)
        .where(User.ID == user_id)
        .values(**update_data)
    )
    await db.commit()
    
    result = await db.execute(select(User).where(User.ID == user_id))
    return result.scalar_one()
