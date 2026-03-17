import json
import asyncio
import difflib
from typing import Dict, Any, Optional
from pydantic import BaseModel
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langchain_openai import ChatOpenAI
from app.core.config import settings
from app.agents.state import AgentState
from app.mcp.tools.amap import amap_search_poi
from app.agents.utils.optimizer_3 import AgentRouteTool

llm = ChatOpenAI(
    api_key=settings.LLM_API_KEY,
    base_url=settings.LLM_BASE_URL,
    model=settings.LLM_MODEL_NAME,
    temperature=0.7,
    streaming=True,
)

CONSTRAINT_TIMEOUT_S = 8
OPTIMIZE_TIMEOUT_S = 45
LLM_TIMEOUT_S = 60

SYSTEM_PROMPT = """You are the 'Traffic Expert'.
Input: A list of candidate places found by the Scout.
Task: Create a logical, optimized travel itinerary.
Optimization Strategy:
1. You have access to a specialized optimization algorithm that handles spatial clustering (grouping nearby places), TSP optimization (shortest path), and direction smoothing (preventing backtracking).
2. Use the context from the Scout to identify the candidates.
3. Organize the places into a coherent schedule.
4. If there are many places, group them by day based on proximity.
5. Provide the final sequence with estimated travel times and distances.

CRITICAL: Your goal is to eliminate 'back-and-forth' movement and ensure a smooth flow.
"""

CONSTRAINT_PROMPT = """You are a travel constraints extractor.
Analyze the user's intent and conversation history to extract travel constraints.
Output a JSON object with the following fields (use null if not mentioned):
- start: Start location name (e.g., specific hotel, airport, railway station).
- end: End location name (usually same as start or airport/station).
- home: Accommodation/Home base name (if the user returns there daily).
- hotel: Hotel name if the user mentions accommodation.
- return_to_start: true/false when user wants to return to start daily.
- max_daily: Maximum POIs per day (default 6).
- max_daily_time: Maximum travel+visit time in minutes per day (default 720).
- trip_days: Total number of days for the trip (e.g., 1, 2, 3). If not mentioned, leave null.

Context:
User Intent: {intent}
City: {city}
Recent Messages:
{history}
"""

class ConstraintSchema(BaseModel):
    start: Optional[str] = None
    end: Optional[str] = None
    home: Optional[str] = None
    hotel: Optional[str] = None
    return_to_start: Optional[bool] = None
    max_daily: Optional[int] = None
    max_daily_time: Optional[int] = None
    trip_days: Optional[int] = None

def _recent_user_text(messages, limit: int = 6) -> str:
    from langchain_core.messages import HumanMessage
    collected = []
    for msg in reversed(messages):
        if isinstance(msg, HumanMessage) and msg.content:
            collected.append(str(msg.content))
        if len(collected) >= limit:
            break
    return "\n".join(reversed(collected))

def _parse_time_to_min(value: Optional[str]) -> Optional[int]:
    if not value or not isinstance(value, str):
        return None
    parts = value.split(":")
    if len(parts) != 2:
        return None
    try:
        h = int(parts[0])
        m = int(parts[1])
        if h < 0 or h > 23 or m < 0 or m > 59:
            return None
        return h * 60 + m
    except Exception:
        return None

def _infer_duration(name: str, poi_type: str) -> int:
    text = f"{name} {poi_type}"
    if any(k in text for k in ["博物馆", "美术馆", "科技馆", "纪念馆", "展览", "展馆"]):
        return 120
    if any(k in text for k in ["公园", "动物园", "植物园", "风景区", "景区", "湖", "山", "森林", "湿地", "海", "沙滩", "湾", "岛", "古镇", "古城", "老街", "古街", "步行街", "广场", "河", "桥"]):
        return 120
    if any(k in text for k in ["寺", "庙", "道观", "教堂", "祠", "宫"]):
        return 90
    if any(k in text for k in ["商场", "购物", "购物中心", "奥特莱斯", "mall"]):
        return 90
    if any(k in text for k in ["餐厅", "饭店", "小吃", "美食", "火锅", "烧烤", "咖啡", "茶", "酒楼", "餐馆", "料理"]):
        return 60
    if any(k in text for k in ["夜市", "夜景", "夜游", "灯光", "酒吧", "夜间"]):
        return 120
    return 60

def _infer_best_visit_time(name: str, poi_type: str, open_time: Optional[str], close_time: Optional[str]) -> Optional[str]:
    text = f"{name} {poi_type}"
    if any(k in text for k in ["夜市", "夜景", "夜游", "灯光", "酒吧", "夜间"]):
        return "Evening"
    if any(k in text for k in ["博物馆", "美术馆", "科技馆", "纪念馆", "展览", "展馆"]):
        return "Morning"
    if any(k in text for k in ["寺", "庙", "道观", "教堂", "祠", "宫"]):
        return "Morning"
    if any(k in text for k in ["商场", "购物", "购物中心", "奥特莱斯", "mall"]):
        return "Afternoon"
    if any(k in text for k in ["餐厅", "饭店", "小吃", "美食", "火锅", "烧烤", "咖啡", "茶", "酒楼", "餐馆", "料理"]):
        return "Evening"
    open_min = _parse_time_to_min(open_time)
    close_min = _parse_time_to_min(close_time)
    if open_min is not None and close_min is not None:
        if close_min >= 20 * 60:
            return "Evening"
        if open_min <= 10 * 60 and close_min <= 17 * 60:
            return "Morning"
        if open_min <= 11 * 60 and close_min >= 18 * 60:
            return "Afternoon"
    return None

def _poi_text(poi: dict) -> str:
    parts = [
        poi.get("name", ""),
        poi.get("type", ""),
        poi.get("typecode", ""),
        poi.get("address", ""),
        poi.get("category", "")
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

def _filter_itinerary_pois(poi_candidates: list[dict], intent: str) -> list[dict]:
    if not poi_candidates:
        return poi_candidates
    non_accommodation = [p for p in poi_candidates if not _is_accommodation(p)]
    if len(non_accommodation) >= 3:
        return non_accommodation
    return poi_candidates

def _user_mentions_start_end(text: str) -> bool:
    if not text:
        return False
    keywords = [
        "起点", "出发", "从", "终点", "结束", "到达", "回程", "返程", "回到", "返回"
    ]
    return any(k in text for k in keywords)

def _looks_like_accommodation_name(name: str) -> bool:
    if not name:
        return False
    return _is_accommodation({"name": name})

def _normalize_poi_candidates(poi_candidates: list[dict]) -> list[dict]:
    normalized = []
    for p in poi_candidates:
        name = p.get("name", "")
        poi_type = p.get("type", "") or p.get("category", "")
        duration = p.get("duration")
        try:
            duration = int(duration)
        except Exception:
            duration = None
        if not duration or duration <= 0:
            duration = _infer_duration(name, poi_type)
        best = p.get("best_visit_time")
        if not best:
            best = _infer_best_visit_time(name, poi_type, p.get("open_time"), p.get("close_time"))
        item = dict(p)
        item["duration"] = duration
        if best:
            item["best_visit_time"] = best
        normalized.append(item)
    return normalized

def _to_bool(value: Any) -> Optional[bool]:
    if value is True or value is False:
        return value
    if isinstance(value, str):
        v = value.strip().lower()
        if v in {"true", "yes", "1", "是", "需要", "返回", "回到"}:
            return True
        if v in {"false", "no", "0", "否", "不需要", "不返回"}:
            return False
    return None

def _summarize_optimization_result(result: dict) -> dict:
    """Summarize the optimization result for the LLM prompt, ensuring JSON serializability."""
    days_summary = []
    days = result.get("days", []) or []
    for idx, day in enumerate(days, start=1):
        pois = []
        for poi in day.get("pois", []) or []:
            pois.append({
                "id": str(poi.get("id") or poi.get("name")),  # Ensure ID is string
                "name": str(poi.get("name"))
            })
        
        day_summary = {
            "day": int(day.get("day") or idx), # Ensure day is int
            "pois": pois
        }
        
        # Helper to safely convert numbers
        def safe_float(val):
            try:
                return float(val)
            except (ValueError, TypeError):
                return 0.0
                
        def safe_int(val):
            try:
                return int(val)
            except (ValueError, TypeError):
                return 0

        if "total_time" in day:
            day_summary["total_time_min"] = safe_int(day.get("total_time"))
        if "wait_time" in day:
            day_summary["wait_time_min"] = safe_int(day.get("wait_time"))
        if "daily_distance" in day:
            day_summary["daily_distance_m"] = safe_float(day.get("daily_distance"))
            
        days_summary.append(day_summary)
        
    summary = {
        "total_days": len(days),
        "days": days_summary
    }
    if result.get("warnings"):
        summary["warnings"] = result.get("warnings")
    return summary

async def _resolve_location(name: str, city: str) -> Optional[Dict[str, Any]]:
    """Search for a location name and return its coordinates and details."""
    if not name:
        return None
    try:
        # Search for the POI
        results = await amap_search_poi(name, city)
        if results and isinstance(results, list) and len(results) > 0:
            query = name.strip().lower()
            scored = []
            for item in results:
                item_name = str(item.get("name", "")).strip()
                if not item_name or "location" not in item:
                    continue
                lower_name = item_name.lower()
                contains = 1.0 if query and query in lower_name else 0.0
                similarity = difflib.SequenceMatcher(None, query, lower_name).ratio() if query else 0.0
                score = contains * 2.0 + similarity
                scored.append((score, item))
            if not scored:
                return None
            scored.sort(key=lambda x: x[0], reverse=True)
            best = scored[0][1]
            lng, lat = map(float, best['location'].split(','))
            return {
                "name": best.get('name', name),
                "lng": lng,
                "lat": lat,
                "address": best.get('address', ''),
                "id": best.get('id', name)
            }
    except Exception as e:
        print(f"⚠️ [Traffic] Failed to resolve location '{name}': {e}")
    return None
def _parse_trip_days_from_text(text: str) -> Optional[int]:
    """Parse trip days from user text directly using pattern matching."""
    if not text:
        return None
    
    # Pattern matching for common expressions
    patterns = [
        (r'(\d+)\s*天\s*(?:游|旅行|行程)?', None),  # "2天", "3天游", "5天行程"
        (r'(?:一|二|三|四|五|六|七|八|九|十|十一|十二|十三|十四|十五)\s*天', None),  # Chinese numbers
        (r'(?:一日|两天|三天|四天|五天|六天|七天|八天|九天|十天)', None),  # "两天", "三天"
        (r'(?:one|two|three|four|five|six|seven|eight|nine|ten)\s*days?', 'en'),  # English
    ]
    
    chinese_num_map = {
        '一': 1, '二': 2, '三': 3, '四': 4, '五': 5, '六': 6, 
        '七': 7, '八': 8, '九': 9, '十': 10, '十一': 11, '十二': 12,
        '十三': 13, '十四': 14, '十五': 15
    }
    
    # Try Arabic numerals first
    import re
    for pattern, _ in patterns[:1]:  # Only check numeric patterns
        match = re.search(pattern, text)
        if match:
            try:
                return int(match.group(1))
            except:
                pass
    
    # Try Chinese numerals
    for key, val in chinese_num_map.items():
        if f'{key}天' in text or f'{key} 天' in text:
            return val
        # Check for "一日", "两天" etc
        chinese_patterns = {'一日': 1, '两天': 2, '三天': 3, '四天': 4, '五天': 5, 
                          '六天': 6, '七天': 7, '八天': 8, '九天': 9, '十天': 10}
        for cn, num in chinese_patterns.items():
            if cn in text:
                return num
    
    return None
async def _extract_constraints(state: AgentState) -> Dict[str, Any]:
    """Extract and resolve constraints from state."""
    intent = state.get("user_intent", "")
    city = state.get("city", "")
    history = _recent_user_text(state.get("messages", []))
    # 0. Try to extract trip_days directly from user text first (more reliable)
    # Combine intent and history for parsing
    combined_text = f"{intent} {history}"
    parsed_trip_days = _parse_trip_days_from_text(combined_text)
    if parsed_trip_days:
        print(f"📅 [Traffic] Directly parsed trip_days from text: {parsed_trip_days}")  
    # 1. LLM Extraction with retry logic
    prompt = CONSTRAINT_PROMPT.format(intent=intent, city=city, history=history)
    raw_constraints = {}
    retry_count = 0
    max_retries = 2
    
    while retry_count <= max_retries:
        try:
            structured_llm = llm.with_structured_output(ConstraintSchema)
            response = await asyncio.wait_for(
                structured_llm.ainvoke([SystemMessage(content=prompt)]),
                timeout=15
            )
            raw_constraints = response.model_dump()
            break  # Success, exit retry loop
        except asyncio.TimeoutError:
            print(f"⏱️ [Traffic] Constraint extraction timeout (attempt {retry_count + 1}/{max_retries + 1})")
            retry_count += 1
            if retry_count <= max_retries:
                await asyncio.sleep(1 * (retry_count ** 2))  # Exponential backoff
        except Exception as e:
            print(f"⚠️ [Traffic] Constraint extraction failed (attempt {retry_count + 1}/{max_retries + 1}): {e}")
            retry_count += 1
            if "connection" in str(e).lower() or "timeout" in str(e).lower():
                if retry_count <= max_retries:
                    await asyncio.sleep(1 * (retry_count ** 2))
            else:
                # Non-retryable error, break immediately
                break
 # BUGFIX: Use parsed trip_days if LLM failed to extract it
    llm_trip_days = raw_constraints.get("trip_days")
    trip_days = llm_trip_days if llm_trip_days and llm_trip_days > 0 else parsed_trip_days
    constraints = {
        "max_daily": raw_constraints.get("max_daily") or 6,
        "max_daily_time": raw_constraints.get("max_daily_time") or 720,
        "trip_days": trip_days
    }
    # Debug log the final trip_days
    print(f"📅 [Traffic] Final trip_days: {trip_days} (LLM: {llm_trip_days}, Parsed: {parsed_trip_days})")
    return_to_start = _to_bool(raw_constraints.get("return_to_start"))
    if return_to_start is not None:
        constraints["return_to_start"] = return_to_start

    # 2. Resolve Locations (Start/End/Home)
    for key in ['start', 'end', 'home', 'hotel']:
        name = raw_constraints.get(key)
        if name:
            resolved = await _resolve_location(name, city)
            if resolved:
                if key == "hotel":
                    constraints["home"] = resolved
                    print(f"📍 [Traffic] Resolved home: {resolved['name']}")
                else:
                    constraints[key] = resolved
                    print(f"📍 [Traffic] Resolved {key}: {resolved['name']}")
            else:
                # Fallback: if we can't resolve, maybe don't include it or include with name only (optimizer might fail if coords missing)
                # Optimizer requires lng/lat. So we skip if not resolved.
                pass

    if constraints.get("home"):
        if not _user_mentions_start_end(history):
            for k in ["start", "end"]:
                if k in constraints and _looks_like_accommodation_name(constraints[k].get("name", "")):
                    constraints.pop(k, None)
        for k in ["start", "end"]:
            if k in constraints and constraints[k].get("name") == constraints["home"].get("name"):
                constraints.pop(k, None)
    
    # 3. Handle trip_days constraint
    # If the user specified trip_days (e.g., 1 day), we might need to filter poi_candidates
    # to avoid the optimizer generating a 12-day plan just because there are many candidates.
    return constraints

def _is_attraction(poi: dict) -> bool:
    """Check if POI is an attraction (not accommodation, not restaurant unless famous)."""
    text = _poi_text(poi)
    if _is_accommodation(poi):
        return False
    # Simplified check: if not accommodation, treat as attraction candidate
    # But maybe filter out generic restaurants if too many?
    return True

def _prioritize_pois(poi_candidates: list[dict], limit: int) -> list[dict]:
    """Select top N POIs based on type and importance."""
    if len(poi_candidates) <= limit:
        return poi_candidates
    
    # 1. Separate by type
    accommodations = []
    attractions = []
    others = []
    
    for p in poi_candidates:
        if _is_accommodation(p):
            accommodations.append(p)
        elif _is_attraction(p):
            attractions.append(p)
        else:
            others.append(p)
            
    # 2. Prioritize
    # We want mostly attractions.
    # Keep 1-2 accommodations if available (for start/end reference), but not too many.
    
    kept = []
    
    # Keep up to 2 accommodations (e.g. user selected hotel)
    if accommodations:
        kept.extend(accommodations[:2])
        
    remaining_slots = limit - len(kept)
    if remaining_slots <= 0:
        return kept
        
    # Fill with attractions
    if attractions:
        kept.extend(attractions[:remaining_slots])
        
    remaining_slots = limit - len(kept)
    if remaining_slots > 0 and others:
        kept.extend(others[:remaining_slots])
        
    return kept

async def traffic_agent(state: AgentState):
    import time
    start_time = time.time()
    print(f"🚗 [节点: 交通专家] 正在启动...")
    messages = state["messages"]
    poi_candidates = state.get("poi_candidates", [])
    
    optimization_result = None
    if poi_candidates:
        print(f"🛣️ [节点: 交通专家] 发现 {len(poi_candidates)} 个候选景点。正在分析约束条件...")
        
        # Extract Constraints
        constraint_start = time.time()
        try:
            constraints = await asyncio.wait_for(_extract_constraints(state), timeout=CONSTRAINT_TIMEOUT_S)
        except Exception as e:
            print(f"⚠️ [节点: 交通专家] 约束提取超时或失败: {e}")
            constraints = {"max_daily": 6, "max_daily_time": 720}
        print(f"⏱️ [节点: 交通专家] 约束提取耗时 {time.time() - constraint_start:.2f}s")
        print(f"📋 [节点: 交通专家] 约束条件: {json.dumps(constraints, ensure_ascii=False)}")

        poi_candidates = _filter_itinerary_pois(poi_candidates, state.get("user_intent", ""))
        
        # Apply trip_days limit if present
        trip_days = constraints.get("trip_days")
        if trip_days and trip_days > 0:
            max_daily = constraints.get("max_daily", 6)
            # Heuristic limit: trip_days * max_daily + small buffer
            # e.g., 1 day * 6 = 6. Buffer to 8.
            limit = int(max_daily * trip_days * 1.5)
            # Ensure at least 4 for 1 day
            limit = max(limit, 4)
            
            if len(poi_candidates) > limit:
                print(f"⚠️ [Traffic] Too many candidates ({len(poi_candidates)}) for {trip_days} days. Prioritizing top {limit}.")
                poi_candidates = _prioritize_pois(poi_candidates, limit)
                
        poi_candidates = _normalize_poi_candidates(poi_candidates)
        print(f"🔄 [节点: 交通专家] 正在运行 Optimizer 3.0 路径优化算法...")
        optimizer = AgentRouteTool()
        
        # Run Optimization
        optimize_start = time.time()
        try:
            optimization_result = await asyncio.wait_for(
                optimizer.optimize_poi_selection(poi_candidates, constraints),
                timeout=OPTIMIZE_TIMEOUT_S
            )
            print(f"✅ [节点: 交通专家] 路径优化完成。")
        except asyncio.TimeoutError:
            print(f"⏱️ [节点: 交通专家] 路径优化超时，改用快速模式。")
            fast_constraints = dict(constraints)
            fast_constraints["fast_mode"] = True
            optimization_result = await optimizer.optimize_poi_selection(poi_candidates, fast_constraints)
            print(f"✅ [节点: 交通专家] 快速路径优化完成。")
        except Exception as e:
            print(f"❌ [节点: 交通专家] 路径优化失败: {e}")
            optimization_result = None
        print(f"⏱️ [节点: 交通专家] 路径优化耗时 {time.time() - optimize_start:.2f}s")

    # Sanitize messages for DeepSeek compatibility
    from app.agents.utils import sanitize_messages
    sanitized_messages = sanitize_messages(list(messages))
    
    # Skip LLM generation for Traffic Agent to avoid duplicate content in Guide
    # We just return a simple confirmation message
    response_content = "行程规划已完成。"
    if optimization_result:
        days_count = len(optimization_result.get("days", []))
        response_content = f"我已经为您规划了 {days_count} 天的行程。"
        
    response = AIMessage(content=response_content)
    
    # Inject optimization result into the prompt if available
    # current_prompt = SYSTEM_PROMPT
    # if optimization_result:
    #     summary = _summarize_optimization_result(optimization_result)
    #     current_prompt += "\n\n关键指令: 只参考以下路线结构与顺序，不要复制或完整复述 JSON。"
    #     current_prompt += f"\n路线结构摘要:\n{json.dumps(summary, ensure_ascii=False, indent=2)}"
    #     current_prompt += "\n\n注意：优化算法已经处理了 TSP（最短路径）和空间聚类。请严格遵循 'days' 字段中提供的顺序。"
    #     current_prompt += "\n如果路线摘要中有 warnings，请在描述中自然提到并给出用户友好建议。"

    # prompt = [SystemMessage(content=current_prompt)] + sanitized_messages
    
    # llm_start = time.time()
    # try:
    #     response = await asyncio.wait_for(llm.ainvoke(prompt), timeout=LLM_TIMEOUT_S)
    # except Exception as e:
    #     print(f"❌ [节点: 交通专家] LLM 调用失败: {e}")
    #     # Create a fallback AIMessage if LLM fails (e.g. content filter error)
    #     # We MUST ensure the optimization_result is passed down for map rendering
    #     fallback_content = "很抱歉，在生成详细解说时遇到了网络限制，但我已经为您计算出了最优路线。请查看下方地图和行程安排。\n\n"
    #     if optimization_result:
    #          # Embed JSON block so frontend can still render the map
    #         fallback_content += f"```json\n{json.dumps(optimization_result, ensure_ascii=False, indent=2)}\n```"
    #     
    #     response = AIMessage(content=fallback_content)
    # print(f"⏱️ [节点: 交通专家] LLM 生成耗时 {time.time() - llm_start:.2f}s")
    
    end_time = time.time()
    print(f"🛣️ [节点: 交通专家] 步骤完成，耗时 {end_time - start_time:.2f}s (工具调用数: {len(response.tool_calls)})")
    
    return {
        "messages": [response],
        "optimization_result": optimization_result
    }
