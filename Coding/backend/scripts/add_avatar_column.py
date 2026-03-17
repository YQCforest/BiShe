
import asyncio
import sys
import os

# Add the project root to python path
sys.path.append(os.getcwd())

from sqlalchemy import text
from app.core.database import engine

async def add_avatar_column():
    print("Adding avatar column to User table...")
    async with engine.begin() as conn:
        try:
            await conn.execute(text("ALTER TABLE User ADD COLUMN avatar VARCHAR(255) DEFAULT '1.png'"))
            print("Column 'avatar' added successfully.")
        except Exception as e:
            if "Duplicate column name" in str(e):
                print("Column 'avatar' already exists.")
            else:
                print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(add_avatar_column())
