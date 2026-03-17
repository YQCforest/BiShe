from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp import FastMCP
from app.mcp.tools.amap import amap_search_poi, amap_driving_direction, amap_weather_info, amap_search_around
from app.mcp.tools.search import search_web

# Initialize FastMCP server
# We name it "tourism-planner"
mcp = FastMCP("tourism-planner")

# Register tools
@mcp.tool()
async def search_places(keywords: str, city: str = None) -> str:
    """Search for places/POIs using Amap API. Returns a list of places."""
    pois = await amap_search_poi(keywords, city)
    # Format the output as a string for LLM consumption
    if not pois:
        return "No places found."
    
    result = []
    for poi in pois:
        result.append(f"- Name: {poi.get('name')}, Location: {poi.get('location')}, Address: {poi.get('address')}")
    return "\n".join(result)

@mcp.tool()
async def get_driving_route(origin: str, destination: str) -> str:
    """Get driving directions. Origin and Destination must be 'longitude,latitude' strings."""
    route = await amap_driving_direction(origin, destination)
    if "error" in route:
        return f"Error finding route: {route['error']}"
        
    distance = int(route.get('distance', 0)) / 1000  # km
    duration = int(route.get('duration', 0)) / 60    # minutes
    
    return f"Driving Route: Distance = {distance} km, Duration = {duration:.1f} minutes."

@mcp.tool()
async def weather_check(city_name: str) -> str:
    """Check weather for a city."""
    # Note: Real implementation might need to convert name to adcode, 
    # but Amap weather API supports some names directly or we rely on the intelligent matching.
    weather = await amap_weather_info(city_name)
    if "error" in weather:
        return f"Error getting weather: {weather['error']}"
    
    report = []
    # Current weather
    if weather.get("lives"):
        cur = weather["lives"][0]
        report.append(f"Current: {cur.get('weather')} {cur.get('temperature')}°C, Humidity: {cur.get('humidity')}%")
    
    # Forecast
    if weather.get("forecasts"):
        casts = weather["forecasts"][0].get("casts", [])
        for cast in casts[:2]: # Just next 2 entries
            report.append(f"Forecast {cast.get('date')}: Day {cast.get('dayweather')}, Night {cast.get('nightweather')}")
            
    return "\n".join(report)

@mcp.tool()
async def search_nearby(location: str, keywords: str) -> str:
    """Search for places near a location (lon,lat)."""
    pois = await amap_search_around(location, keywords)
    if not pois:
        return "No nearby places found."
    
    result = []
    for poi in pois:
        result.append(f"- {poi.get('name')} ({poi.get('type')}) at {poi.get('location')}")
    return "\n".join(result)

@mcp.tool()
async def web_search(query: str, max_results: int = 5) -> str:
    """Search the web for general information, events, or details not found in maps."""
    return await search_web(query, max_results)

if __name__ == "__main__":
    # Allow running this file directly to start the MCP server
    mcp.run()
