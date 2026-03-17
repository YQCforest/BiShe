from typing import Literal
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode

from app.agents.state import AgentState
from app.mcp.tools.amap import amap_search_poi, amap_search_around, amap_driving_direction, amap_weather_info
from app.mcp.tools.search import search_web

# Import our 4 agents
from app.agents.nodes.intent import intent_agent
from app.agents.nodes.scout import scout_agent
from app.agents.nodes.planning_insight import insight_agent
from app.agents.nodes.traffic import traffic_agent
from app.agents.nodes.guide import guide_agent
from app.agents.nodes.validator import validator_agent

# Define the Tool Node that handles all tools
# In a real distributed system, each agent might have its own tool executor, 
# but sharing one "World Tool Node" is easier for this prototype.
all_tools = [amap_search_poi, amap_search_around, amap_driving_direction, amap_weather_info, search_web]
tool_node = ToolNode(all_tools)

# --- Define Logic for Transitions ---

def route_validator(state: AgentState) -> Literal["guide", END]:
    if state.get("next_step") == "revise":
        return "guide"
    return END

def route_intent(state: AgentState) -> Literal["scout", "guide", END]:
    """Dynamic routing based on intent analysis."""
    next_step = state.get("next_step", "plan")
    
    if next_step == "ask":
        # Route to 'guide' to generate a natural language question.
        return "guide"

    if next_step == "answer":
        return "guide" # Go straight to guide for a simple answer
    
    # Linear flow: Intent -> Scout -> Insight -> Traffic -> Guide
    return "scout"

def route_scout(state: AgentState) -> Literal["scout_tool_node", "insight"]:
    last_msg = state["messages"][-1]
    if last_msg.tool_calls:
        return "scout_tool_node"
    return "insight"

def route_insight(state: AgentState) -> Literal["insight_tool_node", "traffic"]:
    last_msg = state["messages"][-1]
    if last_msg.tool_calls:
        return "insight_tool_node"
    return "traffic"

def route_traffic(state: AgentState) -> Literal["traffic_tool_node", "guide"]:
    last_msg = state["messages"][-1]
    if last_msg.tool_calls:
        return "traffic_tool_node"
    return "guide"

def route_validator(state: AgentState) -> Literal["guide", "traffic", END]:
    next_step = state.get("next_step", "")
    if next_step == "guide":
        return "guide"
    elif next_step == "revise":
        return "traffic" # Send back to Traffic Expert to fix issues
    return "guide" # Default proceed

def route_guide(state: AgentState) -> Literal["guide_tool_node", END]:
    last_msg = state["messages"][-1]
    if last_msg.tool_calls:
        return "guide_tool_node"
    return END

# --- Build the Graph ---
workflow = StateGraph(AgentState)

# Add Nodes
workflow.add_node("intent", intent_agent)
workflow.add_node("scout", scout_agent)
workflow.add_node("insight", insight_agent)
workflow.add_node("traffic", traffic_agent)
workflow.add_node("guide", guide_agent)
workflow.add_node("validator", validator_agent)
workflow.add_node("tools", tool_node)

# Set Entry
workflow.set_entry_point("intent")

# --- Refined Approach: Separate Tool Nodes ---
scout_tools = [amap_search_poi, amap_search_around]
insight_tools = [amap_weather_info, search_web]
traffic_tools = [amap_driving_direction]
guide_tools = [amap_weather_info]

workflow.add_node("scout_tool_node", ToolNode(scout_tools))
workflow.add_node("insight_tool_node", ToolNode(insight_tools))
workflow.add_node("traffic_tool_node", ToolNode(traffic_tools))
workflow.add_node("guide_tool_node", ToolNode(guide_tools))

# Add Edges
# 1. Intent routing
workflow.add_conditional_edges("intent", route_intent, {
    "scout": "scout",
    "insight": "insight",
    "guide": "guide",
    END: END
})

# 2. Scout flow (Parallel branch 1)
workflow.add_conditional_edges("scout", route_scout, {
    "scout_tool_node": "scout_tool_node",
    "insight": "insight"
})
workflow.add_edge("scout_tool_node", "scout")

# 3. Insight flow (Parallel branch 2)
workflow.add_conditional_edges("insight", route_insight, {
    "insight_tool_node": "insight_tool_node",
    "traffic": "traffic"
})
workflow.add_edge("insight_tool_node", "insight")

# 4. Traffic flow (Join point)
# Traffic -> Validator
workflow.add_conditional_edges("traffic", route_traffic, {
    "traffic_tool_node": "traffic_tool_node",
    "guide": "guide"
})
workflow.add_edge("traffic_tool_node", "traffic")

# 5. Validator flow (Check logic)
# Validator -> Guide (if OK) OR Traffic (if fix needed)
workflow.add_conditional_edges("validator", route_validator, {
    "guide": "guide",
    "traffic": "traffic"
})

# 6. Guide flow (Final presentation)
# Guide -> END
workflow.add_conditional_edges("guide", route_guide, {
    "guide_tool_node": "guide_tool_node",
    END: END
})
workflow.add_edge("guide_tool_node", "guide")

# Compile
graph = workflow.compile()
