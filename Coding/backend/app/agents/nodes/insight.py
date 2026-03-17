import json
import logging
import httpx
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_openai import ChatOpenAI
from app.core.config import settings
from app.mcp.tools.amap import amap_geocode

# Setup logging
logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

llm = ChatOpenAI(
    api_key=settings.LLM_API_KEY,
    base_url=settings.LLM_BASE_URL,
    model=settings.LLM_MODEL_NAME,
    temperature=0, # Deterministic for extraction
)

SYSTEM_PROMPT = """You are a 'Travel Insight Analyst'. 
Your task is to analyze a travel diary entry and extract two things:
1. The primary location mentioned (a city or specific landmark).
2. A very short summary of the main activity at that location (MAX 10 characters).

Return ONLY a JSON object with keys: "location" and "activity".
Example: {"location": "Nanjing", "activity": "参观夫子庙"}
"""

async def nominatim_geocode(address: str) -> dict | None:
    """
    Geocode using OpenStreetMap Nominatim API (fallback for international locations).
    """
    url = "https://nominatim.openstreetmap.org/search"
    params = {
        "q": address,
        "format": "json",
        "limit": 1
    }
    headers = {
        "User-Agent": "AI_Trip_Planner/1.0"
    }
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params, headers=headers)
            if response.status_code == 200:
                data = response.json()
                if data:
                    return {
                        "location": f"{data[0]['lon']},{data[0]['lat']}"
                    }
    except Exception as e:
        logger.error(f"[InsightAgent] Nominatim fallback failed: {e}")
    
    return None

async def analyze_diary_content(content: str) -> dict | None:
    """
    Analyzes diary content and returns coords and activity summary.
    Returns dict with status, data, and error fields for better tracking.
    """
    logger.info(f"[InsightAgent] Starting analysis for content: {content[:100]}...")
    
    # Step 1: LLM Analysis
    logger.info("[InsightAgent] Step 1/3: Invoking LLM for location extraction...")
    try:
        messages = [
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=f"Diary Content: {content}")
        ]
        
        response = await llm.ainvoke(messages)
        logger.info(f"[InsightAgent] LLM raw response: {response.content}")
    except Exception as e:
        logger.error(f"[InsightAgent] LLM invocation FAILED: {e}")
        return None
    
    # Step 2: Parse JSON response
    logger.info("[InsightAgent] Step 2/3: Parsing LLM response...")
    try:
        # Clean potential markdown JSON formatting
        clean_content = response.content.replace("```json", "").replace("```", "").strip()
        data = json.loads(clean_content)
        
        location = data.get("location")
        activity = data.get("activity", "旅行记录")
        logger.info(f"[InsightAgent] Parsed: location={location}, activity={activity}")
        
        if not location:
            logger.warning("[InsightAgent] No location found in LLM response!")
            return None
            
    except json.JSONDecodeError as e:
        logger.error(f"[InsightAgent] JSON parse FAILED: {e}. Raw content: {response.content}")
        return None
    except Exception as e:
        logger.error(f"[InsightAgent] Parse exception: {e}")
        return None
        
    # Step 3: Geocode the location
    logger.info(f"[InsightAgent] Step 3/3: Geocoding location '{location}'...")
    
    lng_lat = None
    
    # Try Amap first
    try:
        geocode_result = await amap_geocode(location)
        logger.info(f"[InsightAgent] Amap Geocode response: {geocode_result}")
        
        if "error" not in geocode_result:
            location_str = geocode_result.get("location")
            if location_str:
                lng_lat = location_str.split(",")
    except Exception as e:
        logger.warning(f"[InsightAgent] Amap geocode exception: {e}")

    # If Amap failed (or returned error/empty), try Nominatim
    if not lng_lat or len(lng_lat) != 2:
        logger.info(f"[InsightAgent] Amap failed or empty for '{location}', trying Nominatim fallback...")
        fallback_result = await nominatim_geocode(location)
        if fallback_result and "location" in fallback_result:
            lng_lat = fallback_result["location"].split(",")
            logger.info(f"[InsightAgent] Nominatim success: {lng_lat}")
        else:
            logger.error(f"[InsightAgent] All geocoding methods FAILED for '{location}'")
            return None

    if not lng_lat or len(lng_lat) != 2:
        return None
        
    logger.info(f"[InsightAgent] SUCCESS! Geocoded '{location}' to lng={lng_lat[0]}, lat={lng_lat[1]}")
    
    return {
        "lng": float(lng_lat[0]),
        "lat": float(lng_lat[1]),
        "activity": activity[:10] # Ensure 10 chars max
    }
