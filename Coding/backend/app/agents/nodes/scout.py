import asyncio
from langchain_core.messages import SystemMessage
from typing import Optional
from langchain_openai import ChatOpenAI
from app.core.config import settings
from app.agents.state import AgentState
from app.mcp.tools.amap import amap_search_poi, amap_search_around
from app.mcp.tools.search import search_web
import re

llm = ChatOpenAI(
    api_key=settings.LLM_API_KEY,
    base_url=settings.LLM_BASE_URL,
    model=settings.LLM_MODEL_NAME,
    temperature=0.7,
    streaming=True,
)

# Bind tools for the Scout
tools = [amap_search_poi, amap_search_around]
llm_with_tools = llm.bind_tools(tools)

SYSTEM_PROMPT = """You are the 'POI Scout'.
Input: An analysis of user travel intent.
Task: Use the available search tools to find suitable candidates (Attractions, Hotels, Restaurants) matching the intent.

Constraints:
1. Do NOT plan the route yet. Just find the places.
2. If the user mentions a trip (e.g., "play for a day", "visit"), you MUST search for ATTRACTIONS in that city, even if they didn't name specific ones.
3. If the user specifies accommodation (e.g., "hostel", "hotel"), you MUST search for that too.
4. Try to call multiple search tools in PARALLEL in a single turn if possible (e.g. search for 'attractions' and 'hostels' together).
5. If you have already found 3-5 valid places for EACH category implied by the intent, STOP searching.
6. If a target city is known, always include it in the tool parameters and query.
"""

def _extract_time_window_from_text(text: Optional[str]) -> tuple[Optional[str], Optional[str]]:
    if not text:
        return None, None
    if "全天" in text or "24小时" in text:
        return "00:00", "23:59"
    times = re.findall(r"\d{1,2}:\d{2}", text)
    if len(times) >= 2:
        return times[0], times[1]
    return None, None

def _extract_time_window(item: dict) -> tuple[Optional[str], Optional[str]]:
    raw = item.get("opentime")
    if not raw:
        business = item.get("business")
        if isinstance(business, dict):
            raw = business.get("opentime") or business.get("opentime_week") or business.get("opentime2")
        elif isinstance(business, str):
            raw = business
    return _extract_time_window_from_text(raw)

def _normalize_city_name(city: str) -> str:
    if not city:
        return ""
    return city.replace("市", "").replace("省", "").replace("自治区", "").replace("特别行政区", "").strip()

def _poi_matches_city(item: dict, city: str) -> bool:
    if not city:
        return True
    fields = [
        item.get("cityname"),
        item.get("adname"),
        item.get("address"),
        item.get("pname")
    ]
    normalized_city = _normalize_city_name(city)
    present_fields = [f for f in fields if isinstance(f, str) and f.strip()]
    if not present_fields:
        return True
    return any(normalized_city in f for f in present_fields)

def _extract_tool_queries(messages) -> list[dict]:
    queries = []
    from langchain_core.messages import AIMessage
    for msg in messages:
        if isinstance(msg, AIMessage) and msg.tool_calls:
            for call in msg.tool_calls:
                name = call.get("name")
                args = call.get("args") or {}
                if name in {"amap_search_poi", "amap_search_around"} and isinstance(args, dict):
                    queries.append({"name": name, "args": args})
    return queries

def _latest_user_text(messages) -> str:
    from langchain_core.messages import HumanMessage
    for msg in reversed(messages):
        if isinstance(msg, HumanMessage) and msg.content:
            return str(msg.content)
    return ""

def _poi_text(poi: dict) -> str:
    parts = [
        poi.get("name", ""),
        poi.get("type", ""),
        poi.get("typecode", ""),
        poi.get("address", "")
    ]
    return " ".join([p for p in parts if isinstance(p, str)])

def _is_accommodation(poi: dict) -> bool:
    text = _poi_text(poi)
    keywords = [
        "酒店", "宾馆", "旅馆", "旅社", "客栈", "青旅", "青年旅舍", "民宿",
        "hotel", "hostel", "inn", "guesthouse"
    ]
    if any(k in text for k in keywords):
        return True
    typecode = str(poi.get("typecode", ""))
    return typecode.startswith("1001") or typecode.startswith("1000")

def _is_attraction(poi: dict) -> bool:
    text = _poi_text(poi)
    keywords = [
        "景区", "景点", "公园", "博物馆", "美术馆", "展览", "展馆", "纪念馆",
        "古镇", "古城", "古街", "老街", "步行街", "广场", "寺", "庙", "道观",
        "教堂", "山", "湖", "河", "桥", "动物园", "植物园", "海洋馆",
        "湿地", "国家公园", "风景", "风景区"
    ]
    return any(k in text for k in keywords)

def _append_poi_candidates(poi_candidates: list[dict], items: list[dict], city: str) -> None:
    for item in items:
        if 'location' in item and 'name' in item:
            if city and not _poi_matches_city(item, city):
                continue
            loc = item['location'].split(',')
            if len(loc) < 2:
                continue
            poi_id = item.get('id', item['name'])
            if not any(p['id'] == poi_id for p in poi_candidates):
                open_time, close_time = _extract_time_window(item)
                poi_candidates.append({
                    "name": item['name'],
                    "lng": float(loc[0]),
                    "lat": float(loc[1]),
                    "id": poi_id,
                    "address": item.get('address', ''),
                    "type": item.get('type', ''),
                    "typecode": item.get('typecode', ''),
                    "open_time": open_time,
                    "close_time": close_time
                })

async def scout_agent(state: AgentState):
    import time
    start_time = time.time()
    print(f"🔍 [节点: 景点搜寻员] 正在启动...")
    messages = state["messages"]
    
    # Extract POIs from existing history (ToolMessages)
    poi_candidates = list(state.get("poi_candidates", []))
    from langchain_core.messages import ToolMessage
    import json
    
    city = state.get("city", "")
    for msg in messages:
        if isinstance(msg, ToolMessage):
            try:
                data = json.loads(msg.content)
                if isinstance(data, list):
                    _append_poi_candidates(poi_candidates, data, city)
            except:
                continue

    intent_text = f"{state.get('user_intent', '')} {_latest_user_text(messages)}"
    if city and any(k in intent_text for k in ["玩", "游", "旅行", "旅游", "行程", "一日游", "打卡", "参观", "景点"]):
        attraction_candidates = [p for p in poi_candidates if _is_attraction(p)]
        if len(attraction_candidates) < 3:
            keywords_list = [
                f"{city} 景点",
                f"{city} 旅游景点",
                f"{city} 公园",
                f"{city} 博物馆"
            ]
            results = await asyncio.gather(*(amap_search_poi(k, city) for k in keywords_list))
            for data in results:
                if isinstance(data, list):
                    _append_poi_candidates(poi_candidates, data, city)

    # Check for excessive looping
    from langchain_core.messages import AIMessage
    tool_calls_count = sum(1 for m in messages if isinstance(m, AIMessage) and m.tool_calls)
    
    # Force stop if we've searched too many times (e.g., > 2 rounds)
    if tool_calls_count >= 2:
        print(f"⚠️ [Scout] Search limit reached ({tool_calls_count}), forcing stop. Found {len(poi_candidates)} POIs.")
        # Return a message that does NOT have tool calls, which will break the loop in the graph
        return {
            "messages": [AIMessage(content="I have identified the candidate places based on the search results.")],
            "poi_candidates": poi_candidates
        }

    # Sanitize messages for DeepSeek compatibility
    from app.agents.utils import sanitize_messages
    sanitized_messages = sanitize_messages(list(messages))
    
    prompt = [SystemMessage(content=SYSTEM_PROMPT)] + sanitized_messages
    response = await llm_with_tools.ainvoke(prompt)
    
    # Extract POIs from any existing ToolMessages if this is a follow-up call,
    # or just let the tool node handle execution and we'll extract in the next pass.
    # We already extracted at the beginning, so we just update the state if we continue.
    
    # We don't need to re-extract here, but we should make sure we return the updated candidates
    # if we proceed. The state update happens at return.
    
    # However, the logic below (lines 123-151 in original) was doing extraction again.
    # We can remove the duplicate extraction block since we did it at the top.
    
    # But wait, the manual fallback logic (lines 153+) relies on `poi_candidates` being populated.
    # And the return statement at the end returns `poi_candidates`.
    
    # So we can remove the duplicate block.

    if city:
        filtered = [p for p in poi_candidates if _poi_matches_city({"address": p.get("address", "")}, city)]
        if len(filtered) < 3:
            queries = _extract_tool_queries(messages)
            if queries:
                tasks = []
                for q in queries:
                    if q["name"] == "amap_search_poi":
                        keywords = q["args"].get("keywords")
                        if keywords:
                            tasks.append(amap_search_poi(keywords, city))
                if tasks:
                    results = await asyncio.gather(*tasks)
                    for data in results:
                        if isinstance(data, list):
                            _append_poi_candidates(poi_candidates, data, city)
    
    missing_time = [p for p in poi_candidates if not p.get("open_time") or not p.get("close_time")]
    if missing_time:
        sem = asyncio.Semaphore(3)
        async def fetch_time_window(poi: dict):
            if poi.get("open_time") and poi.get("close_time"):
                return
            name = poi.get("name", "")
            address = poi.get("address", "")
            query = f"{name} 营业时间" if not address else f"{name} {address} 营业时间"
            async with sem:
                result = await search_web(query, max_results=3)
            open_time, close_time = _extract_time_window_from_text(result)
            if open_time and close_time:
                poi["open_time"] = open_time
                poi["close_time"] = close_time
        await asyncio.gather(*(fetch_time_window(p) for p in missing_time[:10]))

    end_time = time.time()
    print(f"📍 [节点: 景点搜寻员] 步骤完成，耗时 {end_time - start_time:.2f}s (工具调用数: {len(response.tool_calls)})")
    
    return {
        "messages": [response],
        "poi_candidates": poi_candidates
    }
