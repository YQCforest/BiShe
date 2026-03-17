import asyncio
import sys
import os

# Add backend directory to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../')))

from app.agents.utils.optimizer import POI, TravelRouteOptimizer, AgentRouteTool

async def test_optimizer():
    # 模拟南京案例：总统府和1912街区不应被分开
    candidate_pois = [
        {'id': '1', 'name': '总统府', 'lng': 118.7987, 'lat': 32.0432, 'duration': 120},
        {'id': '2', 'name': '南京1912街区', 'lng': 118.7965, 'lat': 32.0445, 'duration': 90},
        {'id': '3', 'name': '夫子庙', 'lng': 118.7942, 'lat': 32.0215, 'duration': 180},
        {'id': '4', 'name': '秦淮河', 'lng': 118.7920, 'lat': 32.0200, 'duration': 60},
        {'id': '5', 'name': '中山陵', 'lng': 118.8489, 'lat': 32.0549, 'duration': 150},
        {'id': '6', 'name': '明孝陵', 'lng': 118.8430, 'lat': 32.0590, 'duration': 120},
        {'id': '7', 'name': '鸡鸣寺', 'lng': 118.7574, 'lat': 32.0580, 'duration': 60},
        {'id': '8', 'name': '玄武湖', 'lng': 118.7600, 'lat': 32.0720, 'duration': 90},
    ]

    print("=== Testing Optimizer Flow v2 (Nanjing Case) ===")
    agent_tool = AgentRouteTool(amap_key=None)
    
    constraints = {
        'max_daily': 5,
        'start': {'name': '南京站', 'lng': 118.7976, 'lat': 32.0605}
    }
    
    result = await agent_tool.optimize_poi_selection(candidate_pois, constraints)
    
    print(f"Total Distance: {result['metrics']['total_distance']/1000:.2f} km")
    
    for day in result['days']:
        print(f"\nDay {day['day']} (Distance: {day['daily_distance']/1000:.2f} km):")
        for poi in day['pois']:
            print(f"  - {poi['name']}")

    # 验证是否在一起
    all_names = [p['name'] for day in result['days'] for p in day['pois']]
    pres_idx = next(i for i, n in enumerate(all_names) if '总统府' in n)
    zone_idx = next(i for i, n in enumerate(all_names) if '1912' in n)
    
    if abs(pres_idx - zone_idx) == 1:
        print("\n✅ Verification Passed: Presidential Palace and 1912 Block are adjacent.")
    else:
        print("\n❌ Verification Failed: Presidential Palace and 1912 Block are split.")
    
    print("\nTest completed successfully!")

if __name__ == "__main__":
    asyncio.run(test_optimizer())
