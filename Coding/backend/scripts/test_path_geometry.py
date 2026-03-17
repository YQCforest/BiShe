
import asyncio
import sys
import os
from pprint import pprint

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from app.agents.utils.optimizer import AgentRouteTool

async def test_geometry_fetching():
    print("Testing Path Geometry Fetching...")
    tool = AgentRouteTool()
    
    # Test 1: Fetch geometry between two close points in Beijing
    # Tiananmen -> Forbidden City
    start = "116.397428,39.90923" 
    end = "116.397128,39.916527"
    
    print(f"\nFetching route from {start} to {end}...")
    geometry = await tool._fetch_route_geometry(start, end)
    
    if geometry:
        print(f"✅ Success! Received geometry data (length: {len(geometry)})")
        print(f"Sample data: {geometry[:50]}...")
    else:
        print("❌ Failed: No geometry data received")

    # Test 2: End-to-End Optimization with Geometry
    print("\nTesting End-to-End Optimization with Geometry...")
    candidates = [
        {"name": "Tiananmen", "lng": 116.397428, "lat": 39.90923, "duration": 60},
        {"name": "Forbidden City", "lng": 116.397128, "lat": 39.916527, "duration": 120},
        {"name": "Jingshan Park", "lng": 116.397529, "lat": 39.925409, "duration": 60}
    ]
    
    constraints = {"max_daily": 3}
    
    result = await tool.optimize_poi_selection(candidates, constraints)
    
    days = result.get('days', [])
    if not days:
        print("❌ Failed: No days generated")
        return

    day1 = days[0]
    detailed_path = day1.get('detailed_path')
    
    if detailed_path:
        print(f"✅ Success! Optimization result contains 'detailed_path' (length: {len(detailed_path)})")
    else:
        print("❌ Failed: 'detailed_path' is missing or empty")

if __name__ == "__main__":
    asyncio.run(test_geometry_fetching())
