import asyncio
import sys
import os

# Add the project root to python path
sys.path.append(os.getcwd())

from app.mcp.tools.search import search_web

async def test():
    print("Testing search_web in muti_agent environment...")
    try:
        result = await search_web("Shanghai weather today", max_results=2)
        print("\nSearch Result:")
        print(result)
    except Exception as e:
        print(f"\nError: {e}")

if __name__ == "__main__":
    asyncio.run(test())
