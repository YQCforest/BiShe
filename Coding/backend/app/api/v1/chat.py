from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List, Dict, Any, Optional, AsyncGenerator
import json
import asyncio
import re
from datetime import date
from langchain_core.messages import HumanMessage

from app.agents.graph import graph
from app.core.logger import api_logger

router = APIRouter()

class ChatRequest(BaseModel):
    message: str
    history: Optional[List[Dict[str, Any]]] = None

async def chat_stream_generator(message: str, history: Optional[List[Dict[str, Any]]] = None) -> AsyncGenerator[str, None]:
    """
    Generator that yields events from the LangGraph agent.
    Format: event: type \n data: JSON \n\n (SSE)
    """
    from langchain_core.messages import HumanMessage, AIMessage
    
    def is_past_date(text: str) -> bool:
        if not text:
            return False
        past_keywords = ["昨天", "前天", "上周", "上周末", "上个月", "去年", "前年", "上一周", "上月底"]
        if any(k in text for k in past_keywords):
            return True
        today = date.today()
        patterns = [
            r'(\d{4})[年\-/\.](\d{1,2})[月\-/\.](\d{1,2})',
            r'(\d{1,2})[月\-/\.](\d{1,2})'
        ]
        for pattern in patterns:
            for match in re.finditer(pattern, text):
                parts = match.groups()
                try:
                    if len(parts) == 3:
                        y, m, d = map(int, parts)
                    else:
                        y = today.year
                        m, d = map(int, parts)
                    candidate = date(y, m, d)
                    if candidate < today:
                        return True
                except Exception:
                    continue
        return False

    if is_past_date(message):
        yield f"event: text\ndata: {json.dumps({'content': '时间不能倒流，请保持向前走'})}\n\n"
        yield f"event: end\ndata: {json.dumps({'status': 'completed'})}\n\n"
        return

    # Prepare initial messages with history
    messages = []
    if history:
        for m in history:
            if m["role"] == "user":
                messages.append(HumanMessage(content=m["content"]))
            else:
                messages.append(AIMessage(content=m["content"]))
    
    # Trim history to avoid context overflow (limit to ~80k tokens)
    from app.agents.utils.base import trim_messages
    messages = trim_messages(messages, max_tokens=80000)
    
    messages.append(HumanMessage(content=message))
    
    inputs = {"messages": messages}
    full_response_content = ""
    has_streamed_any_text = False
    current_node = None
    json_sent = False
    
    try:
        print(f"--- [流式传输] 开始生成事件，消息内容: {message[:20]}... ---")
        # Set a higher recursion limit for complex graphs with parallel nodes and feedback loops
        config = {"recursion_limit": 100}
        async for event in graph.astream_events(inputs, config=config, version="v2"):
            kind = event["event"]
            name = event.get("name", "Unknown")
            
            # Debug: Log ALL chain events to help diagnose issues
            if kind in ("on_chain_start", "on_chain_end"):
                tags = event.get("tags", [])
                print(f"--- [EVENT] {kind} | name={name} | tags={tags} ---")
            
            # 0. Tool execution visibility (so you can see MCP-like tools being called)
            if kind == "on_tool_start":
                tool_name = event.get("name", "UnknownTool")
                print(f"--- [TOOL START] {tool_name} ---")
            if kind == "on_tool_end":
                tool_name = event.get("name", "UnknownTool")
                print(f"--- [TOOL END] {tool_name} ---")
            
            # 1. Handle Node Transitions for Progress Bar
            if kind == "on_chain_start" and name in ["intent", "scout", "traffic", "guide"]:
                print(f"--- [STREAM] Entering Node: {name} ---")
                yield f"event: progress\ndata: {json.dumps({'node': name})}\n\n"
                current_node = name
            elif kind == "on_chain_end" and name in ["intent", "scout", "traffic", "guide"]:
                print(f"--- [STREAM] Exiting Node: {name} ---")
                if name == "guide":
                    try:
                        output = event["data"].get("output")
                        print(f"--- [STREAM] Guide output type: {type(output)}, keys: {list(output.keys()) if isinstance(output, dict) else 'N/A'} ---")
                        
                        # Try to extract JSON from multiple possible output structures
                        content = None
                        
                        # Structure 1: {"messages": [msg, ...], "itinerary": "..."}
                        if isinstance(output, dict) and "messages" in output:
                            last_msg = output["messages"][-1]
                            content = getattr(last_msg, "content", None)
                            if isinstance(last_msg, dict):
                                content = last_msg.get("content", content)
                            print(f"--- [STREAM] Guide content from messages (len={len(content) if content else 0}) ---")
                        
                        # Structure 2: output might have itinerary directly
                        if not content and isinstance(output, dict) and "itinerary" in output:
                            content = output["itinerary"]
                            print(f"--- [STREAM] Guide content from itinerary (len={len(content) if content else 0}) ---")
                        
                        if content:
                            match = re.search(r"```json[\s\S]*?```", content)
                            if match:
                                json_block = match.group(0)
                                print(f"--- [STREAM] ✅ Found JSON in Guide output (len={len(json_block)}) ---")
                                print(f"--- [STREAM] JSON preview: {json_block[:200]}... ---")
                                if not json_sent:
                                    print("--- [STREAM] Sending JSON as map_data event ---")
                                    yield f"event: map_data\ndata: {json.dumps({'content': json_block})}\n\n"
                                    # Also send as text for backward compatibility
                                    # yield f"event: text\ndata: {json.dumps({'content': json_block})}\n\n"
                                    json_sent = True
                                else:
                                    print("--- [STREAM] JSON already sent, skipping ---")
                            else:
                                print(f"--- [STREAM] ⚠️ No JSON block found in Guide content ---")
                                print(f"--- [STREAM] Content tail (last 300 chars): ...{content[-300:] if content else 'EMPTY'} ---")
                        else:
                            print(f"--- [STREAM] ⚠️ No content found in Guide output ---")
                    except Exception as e:
                        import traceback
                        print(f"--- [STREAM] ❌ Guide JSON extraction failed: {str(e)} ---")
                        traceback.print_exc()
                if current_node == name:
                    current_node = None
            
            # 2. Handle Streaming Text from Assistant
            elif kind == "on_chat_model_stream":
                # Some configurations might put content in different places
                # Try standard content access
                try:
                    content = event["data"]["chunk"].content
                    if content and current_node == "guide":
                        has_streamed_any_text = True
                        full_response_content += content  # Accumulate for dedup check
                        yield f"event: text\ndata: {json.dumps({'content': content})}\n\n"
                except (AttributeError, KeyError):
                    pass
            
            # 3. Handle Chain End - Grab final result if streaming failed
            elif kind == "on_chain_end" and name == "LangGraph":
                print("--- [STREAM] LangGraph Chain Finished ---")
                print(f"--- [STREAM] json_sent={json_sent}, has_streamed_any_text={has_streamed_any_text} ---")
                print(f"--- [STREAM] accumulated_content_len={len(full_response_content)} ---")
                
                # Fallback: If we missed chunks, try to yield the final message from the output
                if not has_streamed_any_text:
                    print("--- [STREAM] FALLBACK: No chunks caught, yielding final message ---")
                    try:
                        final_output = event["data"]["output"]
                        if "messages" in final_output:
                            last_msg = final_output["messages"][-1]
                            msg_content = getattr(last_msg, "content", None) or (last_msg.get("content") if isinstance(last_msg, dict) else None)
                            if msg_content:
                                # BUGFIX: Check if this content is the same as what we already streamed
                                # to prevent duplicate output
                                if msg_content.strip() != full_response_content.strip():
                                    print(f"--- [STREAM] Fallback yielding new content (len={len(msg_content)}) ---")
                                    yield f"event: text\ndata: {json.dumps({'content': msg_content})}\n\n"
                                else:
                                    print(f"--- [STREAM] ⚠️ Fallback content is duplicate of streamed content, skipping ---")
                    except Exception as fe:
                        print(f"--- [STREAM] Fallback failed: {str(fe)} ---")
                else:
                    # BUGFIX: Even if we did stream content, check if we need to send the final message
                    # to avoid cutting off the end of the response
                    try:
                        final_output = event["data"]["output"]
                        if "messages" in final_output:
                            last_msg = final_output["messages"][-1]
                            msg_content = getattr(last_msg, "content", None) or (last_msg.get("content") if isinstance(last_msg, dict) else None)
                            if msg_content and msg_content.strip() != full_response_content.strip():
                                # Only send the missing part (in case streaming was interrupted)
                                missing_content = msg_content[len(full_response_content):]
                                if missing_content.strip():
                                    print(f"--- [STREAM] Sending remaining content (len={len(missing_content)}) ---")
                                    yield f"event: text\ndata: {json.dumps({'content': missing_content})}\n\n"
                    except Exception as fe:
                        print(f"--- [STREAM] Final content check failed: {str(fe)} ---")
                # Final fallback for JSON: scan ALL messages in output for JSON blocks
                if not json_sent:
                    print("--- [STREAM] ⚠️ JSON not yet sent! Scanning final output for JSON... ---")
                    try:
                        final_output = event["data"]["output"]
                        if "messages" in final_output:
                            # Scan all messages (not just last) in case JSON is in an earlier message
                            for msg_idx, msg in enumerate(reversed(final_output["messages"])):
                                content = getattr(msg, "content", None) or (msg.get("content") if isinstance(msg, dict) else None)
                                if content:
                                    match = re.search(r"```json[\s\S]*?```", content)
                                    if match:
                                        json_block = match.group(0)
                                        print(f"--- [STREAM] ✅ Found JSON in message[-{msg_idx+1}] (len={len(json_block)}) ---")
                                        yield f"event: map_data\ndata: {json.dumps({'content': json_block})}\n\n"
                                        # yield f"event: text\ndata: {json.dumps({'content': json_block})}\n\n"
                                        json_sent = True
                                        break
                            if not json_sent:
                                print("--- [STREAM] ❌ No JSON found in any message of final output ---")
                                # Last resort: check optimization_result directly from state
                                opt_result = final_output.get("optimization_result")
                                if opt_result:
                                    print(f"--- [STREAM] Found optimization_result in final state, building map data ---")
                                    from app.agents.nodes.guide import _build_map_locations
                                    city = final_output.get("city", "")
                                    try:
                                        map_locs = await _build_map_locations(opt_result, city)
                                        if map_locs:
                                            map_json_str = json.dumps({"locations": map_locs}, ensure_ascii=False)
                                            json_block = f"```json\n{map_json_str}\n```"
                                            print(f"--- [STREAM] ✅ Built map data from optimization_result ({len(map_locs)} locations) ---")
                                            yield f"event: map_data\ndata: {json.dumps({'content': json_block})}\n\n"
                                            # yield f"event: text\ndata: {json.dumps({'content': json_block})}\n\n"
                                            json_sent = True
                                        else:
                                            print("--- [STREAM] ❌ _build_map_locations returned empty ---")
                                    except Exception as bme:
                                        print(f"--- [STREAM] ❌ _build_map_locations failed: {bme} ---")
                                else:
                                    print("--- [STREAM] ❌ No optimization_result in final output ---")
                    except Exception as fe:
                        import traceback
                        print(f"--- [STREAM] Final JSON extraction failed: {str(fe)} ---")
                        traceback.print_exc()
                
                yield f"event: end\ndata: {json.dumps({'status': 'completed'})}\n\n"

    except asyncio.TimeoutError as e:
        print(f"--- [STREAM] Timeout error: {str(e)} ---")
        api_logger.error(f"Timeout error: {str(e)}", exc_info=True)
        yield f"event: error\ndata: {json.dumps({'detail': 'Request timeout. Please try again.'})}\n\n"
    except Exception as e:
        import traceback
        error_type = type(e).__name__
        error_msg = str(e)
        print(f"--- [STREAM ERROR] {error_type}: {error_msg} ---")
        traceback.print_exc()
        api_logger.error(f"Streaming error ({error_type}): {error_msg}", exc_info=True)
        
        # Provide user-friendly error messages
        if "connection" in error_msg.lower() or "connect" in error_msg.lower():
            user_msg = "Network connection error. Please check your internet connection and try again."
        elif "timeout" in error_msg.lower():
            user_msg = "Request timeout. The server is taking too long to respond. Please try again."
        elif "api" in error_msg.lower():
            user_msg = "API service error. Please try again later."
        else:
            user_msg = f"An error occurred: {error_msg[:100]}. Please try again."
        
        yield f"event: error\ndata: {json.dumps({'detail': user_msg})}\n\n"

@router.post("/chat")
async def chat_endpoint(request: ChatRequest):
    """
    Chat with the intelligent travel agent using streaming.
    """
    api_logger.info(f"Received streaming chat request: {request.message[:50]}...")
    return StreamingResponse(
        chat_stream_generator(request.message, request.history),
        media_type="text/event-stream"
    )
