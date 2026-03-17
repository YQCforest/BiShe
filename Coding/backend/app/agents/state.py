from typing import Annotated, Sequence, TypedDict, Union, List
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages

class AgentState(TypedDict):
    # Chat history
    messages: Annotated[Sequence[BaseMessage], add_messages]
    
    # Structured Data passed between agents
    city: str                  # Target city
    user_intent: str           # Summarized intent (dates, preferences)
    poi_candidates: List[dict] # Structured list of POIs found by Scout
    insights: str              # Cultural insights/tips from Insight agent
    itinerary: str             # Final generated itinerary
    optimization_result: dict  # Result from the optimization algorithm (including path geometry)
    next_step: str             # Next step in the graph (dynamic routing)
    revision_count: int        # Counter for plan revisions to prevent infinite loops
