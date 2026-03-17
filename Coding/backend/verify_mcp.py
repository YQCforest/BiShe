import asyncio
from app.mcp.tools.amap import amap_search_poi, amap_driving_direction

async def main():
    print("--- Verifying Amap POI Search ---")
    # Search for something general, assuming default city or no city works
    pois = await amap_search_poi("KFC", "北京") 
    print(f"Found {len(pois)} POIs for 'KFC' in Beijing")
    if pois:
        print(f"First POI: {pois[0]['name']} at {pois[0]['location']}")
        first_loc = pois[0]['location']
        
        # Now test driving direction with this location
        if len(pois) > 1:
            second_loc = pois[1]['location']
            print("\n--- Verifying Driving Direction ---")
            print(f"Route from {first_loc} to {second_loc}")
            route = await amap_driving_direction(first_loc, second_loc)
            if "distance" in route:
                print(f"Distance: {route['distance']} meters")
                print(f"Duration: {route['duration']} seconds")
            else:
                print(f"Error: {route}")

if __name__ == "__main__":
    asyncio.run(main())
