from langchain_core.messages import SystemMessage
from langchain_openai import ChatOpenAI
from app.core.config import settings
from app.agents.state import AgentState

llm = ChatOpenAI(
    api_key=settings.LLM_API_KEY,
    base_url=settings.LLM_BASE_URL,
    model=settings.LLM_MODEL_NAME,
    temperature=0,
)

SYSTEM_PROMPT = """You are the 'Plan Validator'.
Your task is to review the generated travel itinerary for:
1. Logical consistency (e.g., are the locations in a reasonable order?).
2. Feasibility (e.g., is there enough time between activities?).
3. Matching user intent (e.g., did we cover the requested days/preferences?).

If the plan is good, output "OK".
If there are issues, list them clearly so the Guide can fix them.
"""

async def validator_agent(state: AgentState):
    import time
    start_time = time.time()
    print(f"⚖️ [节点: 行程校验员] 正在启动...")
    itinerary = state.get("itinerary", "")
    if not itinerary and state["messages"]:
        itinerary = state["messages"][-1].content

    user_intent = state.get("user_intent", "")
    revision_count = state.get("revision_count", 0)
    
    # Check if we've reached the maximum number of revisions
    if revision_count >= 2:
        print(f"⚠️ [节点: 行程校验员] 已达到最大修订次数 (2)。正在强制完成。")
        return {
            "next_step": "complete" # Will be mapped to 'guide' in graph
        }

    prompt = [
        SystemMessage(content=SYSTEM_PROMPT),
        SystemMessage(content=f"User Intent: {user_intent}"),
        SystemMessage(content=f"Generated Itinerary: {itinerary}")
    ]
    
    response = await llm.ainvoke(prompt)
    is_valid = "OK" in response.content.upper()
    
    end_time = time.time()
    print(f"🏁 [节点: 行程校验员] 运行完成，耗时 {end_time - start_time:.2f}s. 结果: {'有效 ✅' if is_valid else '无效 ❌'} (修订次数: {revision_count})")
    
    if is_valid:
        # Silent pass - don't add message, just proceed to guide
        return {
            "next_step": "guide"
        }
    else:
        # Critique - add message so Traffic/Guide knows what to fix
        return {
            "messages": [response],
            "next_step": "revise",
            "revision_count": revision_count + 1
        }
