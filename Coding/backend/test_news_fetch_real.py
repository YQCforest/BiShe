import asyncio
import os
import sys

# Add project root to path
sys.path.append(os.getcwd())

from app.services.news_service import fetch_and_store_news

async def main():
    print("Testing news fetch with DuckDuckGo...")
    await fetch_and_store_news()
    print("Done.")

if __name__ == "__main__":
    asyncio.run(main())