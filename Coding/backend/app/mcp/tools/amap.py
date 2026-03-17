import httpx
from typing import List, Dict, Any, Optional
from app.core.config import settings

async def amap_search_poi(keywords: str, city: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Search for Points of Interest (POI) using Amap API.
    
    Args:
        keywords: Search keywords (e.g., "KFC", "Disneyland")
        city: City name or code (optional)
    """
    print(f"\n[MCP Tool] 🔍 amap_search_poi called with keywords: '{keywords}', city: '{city}'")
    url = "https://restapi.amap.com/v3/place/text"
    params = {
        "key": settings.AMAP_API_KEY,
        "keywords": keywords,
        "city": city,
        "children": 1,
        "offset": 20,
        "page": 1,
        "extensions": "all"
    }
    
    async with httpx.AsyncClient() as client:
        response = await client.get(url, params=params)
        data = response.json()
        
    if data.get("status") != "1":
        return []
        
    return data.get("pois", [])

async def amap_driving_direction(origin: str, destination: str) -> Dict[str, Any]:
    """
    Get driving directions between two points.
    
    Args:
        origin: Start location "lon,lat"
        destination: End location "lon,lat"
    """
    # print(f"\n[MCP Tool] 🚗 amap_driving_direction called with origin: '{origin}', destination: '{destination}'")
    url = "https://restapi.amap.com/v3/direction/driving"
    params = {
        "key": settings.AMAP_API_KEY,
        "origin": origin,
        "destination": destination,
        "strategy": 0,  # 0: fast, others available
    }
    
    async with httpx.AsyncClient() as client:
        response = await client.get(url, params=params)
        data = response.json()
        
    if data.get("status") != "1":
        return {"error": data.get("info", "Unknown error")}
        
    route = data.get("route", {})
    if not route.get("paths"):
        return {"error": "No route found"}
        
    # Return the first path found
    return route["paths"][0]

async def amap_weather_info(city: str) -> Dict[str, Any]:
    """
    Get current weather and forecast for a city.
    
    Args:
        city: City adcode or name (e.g., "110000" for Beijing)
    """
    print(f"\n[MCP Tool] 🌤️ amap_weather_info called for city: '{city}'")
    url = "https://restapi.amap.com/v3/weather/weatherInfo"
    params = {
        "key": settings.AMAP_API_KEY,
        "city": city,
        "extensions": "all"  # Get both base and forecast
    }
    
    async with httpx.AsyncClient() as client:
        response = await client.get(url, params=params)
        data = response.json()
        
    if data.get("status") != "1":
        return {"error": data.get("info")}
        
    return {
        "lives": data.get("lives", []),
        "forecasts": data.get("forecasts", [])
    }

async def amap_search_around(location: str, keywords: str, radius: int = 1000) -> List[Dict[str, Any]]:
    """
    Search for POIs around a specific coordinate.
    
    Args:
        location: Center point "lon,lat"
        keywords: Search keywords
        radius: Search radius in meters (default 1000)
    """
    print(f"\n[MCP Tool] ⭕ amap_search_around called at: '{location}', keywords: '{keywords}'")
    url = "https://restapi.amap.com/v3/place/around"
    params = {
        "key": settings.AMAP_API_KEY,
        "location": location,
        "keywords": keywords,
        "radius": radius,
        "offset": 10,
        "page": 1,
        "extensions": "all"
    }
    
    async with httpx.AsyncClient() as client:
        response = await client.get(url, params=params)
        data = response.json()
        
    if data.get("status") != "1":
        return []
        
    return data.get("pois", [])

async def amap_geocode(address: str, city: Optional[str] = None) -> Dict[str, Any]:
    """
    Get coordinates (longitude, latitude) for a given address.
    """
    url = "https://restapi.amap.com/v3/geocode/geo"
    params = {
        "key": settings.AMAP_API_KEY,
        "address": address,
        "city": city
    }
    
    async with httpx.AsyncClient() as client:
        response = await client.get(url, params=params)
        data = response.json()
        
    if data.get("status") != "1" or not data.get("geocodes"):
        return {"error": data.get("info", "No geocode found")}
        
    return data["geocodes"][0]

async def amap_regeo(location: str) -> Dict[str, Any]:
    """
    Get address information from coordinates (reverse geocoding).
    
    Args:
        location: "lon,lat"
    """
    url = "https://restapi.amap.com/v3/geocode/regeo"
    params = {
        "key": settings.AMAP_API_KEY,
        "location": location,
        "extensions": "base"
    }
    
    async with httpx.AsyncClient() as client:
        response = await client.get(url, params=params)
        data = response.json()
        
    if data.get("status") != "1":
        return {"error": data.get("info", "Regeo failed")}
        
    return data.get("regeocode", {})

