from langchain_core.messages import SystemMessage, AIMessage
from langchain_openai import ChatOpenAI
from app.core.config import settings
from app.agents.state import AgentState
from app.mcp.tools.amap import amap_weather_info, amap_search_poi
import asyncio

llm = ChatOpenAI(
    api_key=settings.LLM_API_KEY,
    base_url=settings.LLM_BASE_URL,
    model=settings.LLM_MODEL_NAME,
    temperature=0.7,
    streaming=True,
)

SYSTEM_PROMPT = """You are the 'Tour Guide', a professional travel consultant.
Context: You have received an optimized itinerary from the Traffic Expert in JSON format (under 'Data').
Goal: Present this itinerary to the user in a professional, engaging, and structured format.

Instructions:
1. **Language**: **ALWAYS USE CHINESE (Simplified)** for the conversational part.
2. **Strict Adherence to Data**:
   - You MUST describe ONLY the POIs listed in the 'Data' JSON.
   - Do NOT add any attractions that are not in the JSON.
   - Follow the EXACT order of days and POIs provided in the JSON.
   - If the JSON has 2 days, your response MUST have exactly 2 days.
3. **Presentation**: Present the plan day-by-day. Use emojis and clear formatting.
   - Do NOT say "The plan is reasonable" or critique via analysis.
   - Instead, Say "这是为您定制的南京一日游方案！" (Here is your optimized trip...)
   - Describe why the route is efficient based on the data.
4. **Weather Check**: Use provided weather info if available. If rain is forecast, seamlessly suggest indoor backups.
5. **Closing**: Wish the user a great trip.

6. **Mandatory Output**: At the very end of your response, you MUST output a JSON block containing the map locations data.
   Format:
   ```json
   {"locations": [
     {"name": "...", "location": "lng,lat", "description": "一两句简短的景点特色介绍", "day": 1},
     ...
   ]}
   ```
   Use the EXACT `lng` and `lat` from the Data for the `location` field (formatted as "lng,lat"). The `description` should be engaging and brief.
"""

from langchain_core.runnables.config import RunnableConfig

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

def _filter_display_pois(days: list[dict]) -> list[dict]:
    if not days:
        return days
    all_pois = []
    for day in days:
        all_pois.extend(day.get("pois", []) or [])
    non_accommodation = [p for p in all_pois if not _is_accommodation(p)]
    if len(non_accommodation) < 3:
        return days
    filtered_days = []
    for day in days:
        filtered = [p for p in day.get("pois", []) or [] if not _is_accommodation(p)]
        filtered_days.append({**day, "pois": filtered})
    return filtered_days

def _poi_location_str(poi: dict) -> str | None:
    try:
        lng = poi.get("lng", poi.get("longitude"))
        lat = poi.get("lat", poi.get("latitude"))
        if lng is None or lat is None:
            return None
        lng = float(lng)
        lat = float(lat)
        if lng == 0 or lat == 0:
            return None
        return f"{lng},{lat}"
    except Exception:
        return None

async def _resolve_poi_location(name: str, city: str) -> str | None:
    if not name:
        return None
    try:
        results = await amap_search_poi(name, city)
        if results and isinstance(results, list) and len(results) > 0:
            best = results[0]
            if "location" in best:
                return best["location"]
    except Exception:
        return None
    return None

async def _build_map_locations(optimization_result: dict, city: str) -> list[dict]:
    import asyncio
    locations = []
    pending = []
    days = optimization_result.get("days", []) or []
    days = _filter_display_pois(days)
    for idx, day in enumerate(days, start=1):
        # BUGFIX: Ensure day_no is a valid integer
        # day.get("day") should return an int, but if it's somehow corrupted (None, 0, or a non-int),
        # use idx as fallback. Always convert to int to prevent any data corruption.
        day_no = day.get("day")
        if isinstance(day_no, int) and day_no > 0:
            # Use the day value from the day object if it's valid
            day_no = day_no
        else:
            # Fallback to enumerate index
            day_no = idx
        
        for poi in day.get("pois", []) or []:
            loc_str = _poi_location_str(poi)
            if loc_str:
                locations.append({
                    "name": poi.get("name", ""),
                    "location": loc_str,
                    "description": poi.get("address", "") or poi.get("description", ""),
                    "day": day_no
                })
            else:
                placeholder_index = len(locations)
                locations.append(None)
                pending.append((placeholder_index, poi.get("name", ""), day_no, poi))

    if pending:
        sem = asyncio.Semaphore(3)
        async def resolve_one(name: str) -> str | None:
            async with sem:
                return await _resolve_poi_location(name, city)
        resolved = await asyncio.gather(*(resolve_one(p[1]) for p in pending))
        for (idx, name, day_no, poi), loc_str in zip(pending, resolved):
            if not loc_str:
                continue
            locations[idx] = {
                "name": name,
                "location": loc_str,
                "description": poi.get("address", "") or poi.get("description", ""),
                "day": day_no
            }
    return [loc for loc in locations if loc]

async def _get_weather_context(city: str) -> str:
    if not city:
        return ""
    try:
        data = await amap_weather_info(city)
        if not data or "error" in data:
            return ""
        lives = data.get("lives", [])
        forecasts = data.get("forecasts", [])
        payload = {
            "lives": lives[:1],
            "forecasts": forecasts[:1]
        }
        import json
        return f"WeatherInfo: {json.dumps(payload, ensure_ascii=False)}"
    except Exception:
        return ""

async def guide_agent(state: AgentState, config: RunnableConfig):
    import time
    start_time = time.time()
    print(f"🗺️ [节点: 旅游向导] 正在启动...")
    messages = state["messages"]
    insights = state.get("insights", "")
    next_step = state.get("next_step", "plan")

    # If the intent was just to 'ask' for clarification, or 'answer' a simple question,
    # we don't need the complex itinerary prompt.
    if next_step == "ask":
        # The intent agent has already generated a JSON with what needs to be asked.
        # But that JSON is in the last message content.
        # We need to construct a prompt to convert that JSON (or the intent) into a natural Chinese question.
        current_prompt = """You are a helpful travel assistant.
        The user has a request, but some information is missing or unclear (e.g., specific location, time).
        Based on the conversation history, please ask the user polite follow-up questions in Chinese to clarify their needs.
        Do NOT output JSON. Just speak naturally.
        """
        prompt = [SystemMessage(content=current_prompt)] + list(messages)
        
        # Add error handling for LLM call
        response = None
        try:
            response = await asyncio.wait_for(llm.ainvoke(prompt, config=config), timeout=30)
        except asyncio.TimeoutError:
            print("⏱️ [Guide] 'ask' mode LLM call timeout, using fallback")
            response = AIMessage(content="请您提供更多信息，比如：具体的日期、人数、预算或特别的兴趣偏好？")
        except Exception as e:
            print(f"❌ [Guide] 'ask' mode LLM call failed: {e}, using fallback")
            response = AIMessage(content="请您提供更多信息，比如：具体的日期、人数、预算或特别的兴趣偏好？")
        
        return {
            "messages": [response],
            "itinerary": response.content
        }
    
    # Sanitize messages for DeepSeek compatibility
    from app.agents.utils import sanitize_messages
    sanitized_messages = sanitize_messages(list(messages))
    
    # BUGFIX: Remove consecutive duplicate AI messages to prevent repetition
    # This can happen if the guide node is called multiple times or messages are incorrectly persisted
    deduplicated = []
    last_content = None
    for msg in sanitized_messages:
        from langchain_core.messages import AIMessage
        if isinstance(msg, AIMessage):
            # Skip if this is a duplicate of the last AI message
            if msg.content == last_content and msg.content and "这是为您定制的" in str(msg.content):
                print(f"⚠️ [Guide] Skipping duplicate AI message (len={len(msg.content)})")
                continue
            last_content = msg.content
        else:
            last_content = None
        deduplicated.append(msg)
    sanitized_messages = deduplicated
    
    # Inject insights into the system prompt or as a new system message
    insight_msg = f"Additional Cultural/Weather Insights: {insights}" if insights else ""
    
    # Inject optimization result with detailed paths
    optimization_result = state.get("optimization_result")
    
    # Fallback: If optimization failed but we have candidates, show them
    if not optimization_result:
        poi_candidates = state.get("poi_candidates")
        if poi_candidates:
            print(f"⚠️ [Guide] No optimization result, falling back to {len(poi_candidates)} candidates")
            if len([p for p in poi_candidates if not _is_accommodation(p)]) >= 3:
                poi_candidates = [p for p in poi_candidates if not _is_accommodation(p)]
            # Construct a dummy result for map display
            optimization_result = {
                "days": [{
                    "day": 1,
                    "pois": poi_candidates
                }],
                "is_fallback": True
            }

    current_prompt = SYSTEM_PROMPT + "\n\n" + insight_msg
    if optimization_result:
        # Strip detailed paths to save tokens and generation time
        # Frontend now uses AMap.Driving for real-time routing
        import json
        from app.agents.utils.base import estimate_tokens
        
        # Deep copy to avoid modifying state
        import copy
        opt_data = copy.deepcopy(optimization_result)
        
        # Helper to recursively convert numpy types to native python types
        def convert_numpy_types(obj):
            import numpy as np
            if isinstance(obj, dict):
                return {k: convert_numpy_types(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [convert_numpy_types(i) for i in obj]
            elif isinstance(obj, (np.int_, np.intc, np.intp, np.int8,
                                np.int16, np.int32, np.int64, np.uint8,
                                np.uint16, np.uint32, np.uint64)):
                return int(obj)
            elif isinstance(obj, (np.float16, np.float32, np.float64)):
                return float(obj)
            elif isinstance(obj, (np.ndarray,)):
                return convert_numpy_types(obj.tolist())
            return obj

        opt_data = convert_numpy_types(opt_data)

        # Remove detailed_path from data
        if 'days' in opt_data:
            for day in opt_data['days']:
                if 'pois' in day:
                    for poi in day['pois']:
                        if 'detailed_path' in poi:
                            del poi['detailed_path']
        
        opt_json = json.dumps(opt_data, ensure_ascii=False)
        current_prompt += f"\nData:\n{opt_json}"

    prompt = [SystemMessage(content=current_prompt)]
    city = state.get("city", "")
    weather_ctx = await _get_weather_context(city)
    if weather_ctx:
        prompt.append(SystemMessage(content=weather_ctx))
    prompt += sanitized_messages
    
    # BUGFIX: Add error handling and retry logic for LLM calls
    response = None
    retry_count = 0
    max_retries = 2
    
    while retry_count <= max_retries:
        try:
            print(f"🗺️ [Guide] Invoking LLM (attempt {retry_count + 1}/{max_retries + 1})...")
            response = await asyncio.wait_for(llm.ainvoke(prompt, config=config), timeout=60)
            break  # Success
        except asyncio.TimeoutError:
            print(f"⏱️ [Guide] LLM call timeout (attempt {retry_count + 1}/{max_retries + 1})")
            retry_count += 1
            if retry_count <= max_retries:
                await asyncio.sleep(2 * (retry_count ** 2))
        except Exception as e:
            print(f"❌ [Guide] LLM call failed (attempt {retry_count + 1}/{max_retries + 1}): {type(e).__name__}: {e}")
            retry_count += 1
            if "connection" in str(e).lower() or "timeout" in str(e).lower():
                if retry_count <= max_retries:
                    await asyncio.sleep(2 * (retry_count ** 2))
            else:
                # For content policy errors or non-connection errors, fallback immediately
                break
    
    # If all retries failed, return a fallback response
    if response is None:
        print("⚠️ [Guide] LLM call failed after all retries, returning fallback response")
        fallback_content = "很抱歉，由于网络问题，我无法生成详细的旅行攻略。但您的路线已经规划完毕，请查看地图获取详细信息。"
        response = AIMessage(content=fallback_content)
     # BUGFIX: Extract user requested trip days from messages for map display
    user_trip_days = None
    try:
        from langchain_core.messages import HumanMessage
        for msg in reversed(state.get("messages", [])):
            if isinstance(msg, HumanMessage):
                text = msg.content or ""
                # Try to parse trip days from user message
                import re
                match = re.search(r'(\d+)\s*天', text)
                if match:
                    user_trip_days = int(match.group(1))
                    print(f"📅 [Guide] Extracted user_trip_days from message: {user_trip_days}")
                    break
                # Also check Chinese numbers
                chinese_nums = {'一': 1, '二': 2, '两': 2, '三': 3, '四': 4, '五': 5,
                               '六': 6, '七': 7, '八': 8, '九': 9, '十': 10}
                for cn, num in chinese_nums.items():
                    if f'{cn}天' in text or f'{cn} 天' in text:
                        user_trip_days = num
                        print(f"📅 [Guide] Extracted user_trip_days (Chinese) from message: {user_trip_days}")
                        break
                if user_trip_days:
                    break
    except Exception as e:
        print(f"⚠️ [Guide] Failed to extract user_trip_days: {e}")
    if optimization_result:
        # Enforce user_trip_days limit if available
        if user_trip_days and user_trip_days > 0:
            days = optimization_result.get("days", [])
            if len(days) > user_trip_days:
                print(f"✂️ [Guide] Trimming itinerary from {len(days)} to {user_trip_days} days based on user request")
                optimization_result["days"] = days[:user_trip_days]

        print(f"📍 [Guide] Found optimization_result with {len(optimization_result.get('days', []))} days")
    else:
        print("📍 [Guide] No optimization_result in state")
    
    end_time = time.time()
    print(f"📖 [节点: 旅游向导] 步骤完成，耗时 {end_time - start_time:.2f}s (工具调用数: {len(response.tool_calls)})")
    print(f"--- [AGENT] Tour Guide Completed: {response.content[:50]}... ---")
    
    return {
        "messages": [response],
        "itinerary": response.content
    }
