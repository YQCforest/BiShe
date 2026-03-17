from langchain_core.messages import SystemMessage, HumanMessage
from langchain_openai import ChatOpenAI
from app.core.config import settings
from app.agents.state import AgentState
from app.mcp.tools.amap import amap_weather_info
from app.mcp.tools.search import search_web

llm = ChatOpenAI(
    api_key=settings.LLM_API_KEY,
    base_url=settings.LLM_BASE_URL,
    model=settings.LLM_MODEL_NAME,
    temperature=0.7,
    streaming=True,
)

# Bind weather tool for Insight Agent
tools = [amap_weather_info, search_web]
llm_with_tools = llm.bind_tools(tools)

SYSTEM_PROMPT = """You are the 'Cultural & Context Analyst'.
Input: User travel intent and target city.
Task: 
1. Provide cultural background, local customs, and travel tips for the target city.
2. Check the current weather using the weather tool if a specific time is mentioned.
3. Suggest the best time to visit and any seasonal advice.
4. Use the web search tool to find latest events, festivals, or specific details if needed.

Output: A concise summary of insights that will help the Guide create a better itinerary.
"""

async def insight_agent(state: AgentState):
    import time
    import asyncio
    from langchain_core.messages import AIMessage
    
    start_time = time.time()
    print(f"💡 [节点: 深度分析员] 正在启动...")
    messages = state["messages"]
    city = state.get("city", "")
    user_query = ""
    for msg in reversed(messages):
        if isinstance(msg, HumanMessage) and msg.content:
            user_query = str(msg.content)
            break
    
    # Sanitize messages for DeepSeek compatibility
    from app.agents.utils import sanitize_messages
    sanitized_messages = sanitize_messages(list(messages))

    extra_system = None
    if user_query:
        keywords = ["活动", "展览", "演出", "节庆", "音乐会", "市集", "发布会", "比赛", "赛事", "今晚", "今天", "明天", "周末", "本周末", "近期"]
        if any(k in user_query for k in keywords):
            query = user_query if not city or city in user_query else f"{city} {user_query}"
            try:
                search_result = await asyncio.wait_for(search_web(query, max_results=5), timeout=5)
                extra_system = SystemMessage(content=f"Web search results:\n{search_result}")
            except Exception as e:
                print(f"⚠️ [深度分析员] Web search failed: {e}, continuing without search results")
                extra_system = None

    prompt = [SystemMessage(content=SYSTEM_PROMPT)]
    if extra_system:
        prompt.append(extra_system)
    prompt += sanitized_messages
    
    # BUGFIX: Add retry logic with exponential backoff for connection errors
    max_retries = 3
    retry_delay = 2
    last_error = None
    
    for attempt in range(max_retries):
        try:
            print(f"💡 [深度分析员] 尝试调用LLM (attempt {attempt + 1}/{max_retries})...")
            response = await asyncio.wait_for(llm_with_tools.ainvoke(prompt), timeout=30)
            
            end_time = time.time()
            print(f"✨ [节点: 深度分析员] 步骤完成，耗时 {end_time - start_time:.2f}s (工具调用数: {len(response.tool_calls)})")
            
            return {
                "messages": [response],
                "insights": response.content
            }
        except asyncio.TimeoutError:
            last_error = "LLM call timeout"
            print(f"⏱️ [深度分析员] 调用超时 (attempt {attempt + 1}/{max_retries})")
            if attempt < max_retries - 1:
                await asyncio.sleep(retry_delay)
                retry_delay *= 2  # Exponential backoff
        except Exception as e:
            last_error = str(e)
            print(f"❌ [深度分析员] LLM调用失败 (attempt {attempt + 1}/{max_retries}): {type(e).__name__}: {e}")
            if attempt < max_retries - 1:
                # Only retry on connection-like errors, not on content policy errors
                if "connection" in str(e).lower() or "timeout" in str(e).lower() or "connect" in str(e).lower():
                    await asyncio.sleep(retry_delay)
                    retry_delay *= 2
                else:
                    # For non-connection errors, return fallback immediately
                    break
            
    # If all retries failed, return a fallback response
    print(f"⚠️ [深度分析员] 所有重试均失败，返回降级响应。最后错误: {last_error}")
    fallback_content = f"由于临时网络问题，无法获取详细的文化和天气信息。我将继续为您规划行程。"
    fallback_response = AIMessage(content=fallback_content)
    
    end_time = time.time()
    print(f"✨ [节点: 深度分析员] 步骤完成（降级模式），耗时 {end_time - start_time:.2f}s")
    
    return {
        "messages": [fallback_response],
        "insights": fallback_content
    }
