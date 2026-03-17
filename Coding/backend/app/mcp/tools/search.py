import asyncio
from ddgs import DDGS
from functools import partial
from typing import List, Dict, Any

def _search_sync(query: str, max_results: int) -> list:
    results = []
    with DDGS() as ddgs:
        # DDGS.text returns an iterator
        for r in ddgs.text(query, max_results=max_results):
            results.append(r)
    return results

async def search_web(query: str, max_results: int = 5) -> str:
    """
    Search the web for information using DuckDuckGo.
    
    Args:
        query: The search query.
        max_results: Maximum number of results to return (default 5).
    """
    print(f"\n[MCP Tool] 🌐 search_web called with query: '{query}'")
    try:
        loop = asyncio.get_running_loop()
        results = await loop.run_in_executor(None, partial(_search_sync, query, max_results))
        
        if not results:
            return "No results found."
            
        formatted_results = []
        for i, res in enumerate(results, 1):
            title = res.get('title', 'No title')
            link = res.get('href', '#')
            snippet = res.get('body', 'No description')
            formatted_results.append(f"{i}. [{title}]({link})\n   {snippet}")
            
        return "\n\n".join(formatted_results)
    except Exception as e:
        return f"Error performing search: {str(e)}"
