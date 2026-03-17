from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langchain_openai import ChatOpenAI
from app.core.config import settings
from app.agents.state import AgentState

# Specialized LLM for Intent Analysis (can change model/temp if needed)
llm = ChatOpenAI(
    api_key=settings.LLM_API_KEY,
    base_url=settings.LLM_BASE_URL,
    model=settings.LLM_MODEL_NAME,
    temperature=0.5, # Lower temp for extraction
    streaming=True,
)

SYSTEM_PROMPT = """You are the 'Intent Analyst' for a travel system.
Your job is to read the conversation and extract:
1. The target city.
2. A summary of the user's preferences, budget, and timing.
3. Determine the 'next_step':
   - 'plan': If the user wants a multi-day itinerary or comprehensive planning.
   - 'answer': If it's a simple question (e.g., weather, "where is X", "hello").
   - 'ask': If information (like city) is missing.

Output your findings in JSON format:
{
  "city": "...",
  "preferences": "...",
  "next_step": "plan" | "answer" | "ask"
}
"""

async def intent_agent(state: AgentState):
    import time
    import asyncio
    from langchain_core.messages import AIMessage
    
    start_time = time.time()
    print("\n" + "="*50)
    print(f"🚀 [节点: 意图分析器] 正在启动...")
    print("="*50)
    messages = state["messages"]
    
    from app.agents.utils import sanitize_messages
    sanitized_messages = sanitize_messages(list(messages))
    
    prompt = [SystemMessage(content=SYSTEM_PROMPT)] + sanitized_messages
    
    # BUGFIX: Add error handling and retry logic
    response = None
    retry_count = 0
    max_retries = 2
    
    while retry_count <= max_retries:
        try:
            print(f"🚀 [意图分析器] 调用LLM (attempt {retry_count + 1}/{max_retries + 1})...")
            response = await asyncio.wait_for(llm.ainvoke(prompt), timeout=20)
            break  # Success
        except asyncio.TimeoutError:
            print(f"⏱️ [意图分析器] Timeout (attempt {retry_count + 1}/{max_retries + 1})")
            retry_count += 1
            if retry_count <= max_retries:
                await asyncio.sleep(1 * (retry_count ** 2))
        except Exception as e:
            print(f"❌ [意图分析器] LLM call failed (attempt {retry_count + 1}/{max_retries + 1}): {e}")
            retry_count += 1
            if "connection" in str(e).lower() or "timeout" in str(e).lower():
                if retry_count <= max_retries:
                    await asyncio.sleep(1 * (retry_count ** 2))
            else:
                break
    
    if response is None:
        print("⚠️ [意图分析器] All retries failed, returning fallback response")
        # Return default safe response
        fallback_response = AIMessage(content='{"city": "", "next_step": "ask", "clarification": "请提供您想要访问的城市名称"}')
        response = fallback_response
    
    content = response.content
    import json
    import re
    
    try:
        json_match = re.search(r'\{.*\}', content, re.DOTALL)
        if json_match:
            data = json.loads(json_match.group())
            city = data.get("city", "")
            next_step = data.get("next_step", "plan")
            preferences = data.get("preferences", "")
        else:
            city = ""
            next_step = "plan"
            preferences = content
    except:
        city = ""
        next_step = "plan"
        preferences = content

    end_time = time.time()
    print(f"✅ [节点: 意图分析器] 运行完成，耗时 {end_time - start_time:.2f}s")
    print(f"   -> 下一步: {next_step}, 目标城市: {city}")
    print("="*50 + "\n")
    
    return {
        "messages": [response],
        "city": city,
        "user_intent": preferences,
        "next_step": next_step,
        "revision_count": 0 # Initialize revision count
    }
