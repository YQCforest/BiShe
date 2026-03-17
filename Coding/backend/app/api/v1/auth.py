from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from app.core.database import get_db
from app.models.user import User
from app.core.config import settings
from datetime import datetime, timedelta
import jwt
# Using simple hashing for now as per user request to "implement logic" 
# but in a real app would use passlib/bcrypt

router = APIRouter()

class AuthRequest(BaseModel):
    id: int
    password: str
    name: str = None # Only for register

class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: int
    user_name: str
    level: int

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

@router.post("/register")
async def register(request: AuthRequest, db: AsyncSession = Depends(get_db)):
    # Check if user exists
    result = await db.execute(select(User).where(User.ID == request.id))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Account already exists")
    
    new_user = User(
        ID=request.id,
        Name=request.name or f"User_{request.id}",
        password=request.password, # Plain text as per user's current request "password存入到password字段"
        等级=0
    )
    db.add(new_user)
    await db.commit()
    
    token = create_access_token({"sub": str(new_user.ID)})
    return AuthResponse(
        access_token=token, 
        user_id=new_user.ID, 
        user_name=new_user.Name,
        level=new_user.等级
    )

@router.post("/login")
async def login(request: AuthRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.ID == request.id))
    user = result.scalar_one_or_none()
    
    if not user or user.password != request.password:
        raise HTTPException(status_code=401, detail="Invalid account or password")
    
    token = create_access_token({"sub": str(user.ID)})
    return AuthResponse(
        access_token=token, 
        user_id=user.ID, 
        user_name=user.Name,
        level=user.等级
    )
