import asyncio
import os
from langchain_core.messages import HumanMessage
from app.agents.graph import graph

# Ensure we are in the right directory or environment
# This script assumes 'app' is in python path. 
# Run with 'python -m verify_agent' or similar if needed, 
# but setting PYTHONPATH=. is often enough.

async def main():
    print("--- Verifying Agent ---")
    
    user_input = "帮我查一下北京天安门附近的肯德基，然后告诉我怎么开车过去。"
    print(f"User: {user_input}")
    
    inputs = {"messages": [HumanMessage(content=user_input)]}
    
    # Stream the events to see what's happening
    print("\n--- Agent Execution Stream ---")
    async for event in graph.astream(inputs):
        for key, value in event.items():
            print(f"\n[Node: {key}]")
            # print(value) # Uncomment to see full state
            if "messages" in value:
                last_msg = value["messages"][-1]
                if last_msg.type == "ai":
                    if last_msg.tool_calls:
                        print(f"AI Tool Call: {last_msg.tool_calls}")
                    else:
                        print(f"AI Response: {last_msg.content}")
                elif last_msg.type == "tool":
                    print(f"Tool Output: {last_msg.content}")

if __name__ == "__main__":
    asyncio.run(main())
