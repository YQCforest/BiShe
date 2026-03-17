import json
from typing import List, Union
from langchain_core.messages import BaseMessage, ToolMessage, AIMessage, HumanMessage, SystemMessage

def estimate_tokens(text: str) -> int:
    """
    Roughly estimate the number of tokens in a string.
    Rule of thumb: 1 token ≈ 4 characters for English, 1-2 chars for Chinese.
    We'll use a conservative 1 token ≈ 3 characters.
    """
    if not text:
        return 0
    return len(text) // 3

def trim_messages(messages: List[BaseMessage], max_tokens: int = 100000) -> List[BaseMessage]:
    """
    Trim messages from the beginning to fit within max_tokens.
    Always preserves the SystemMessage if present at the start.
    """
    if not messages:
        return []
        
    system_msg = None
    other_messages = []
    
    if isinstance(messages[0], SystemMessage):
        system_msg = messages[0]
        other_messages = messages[1:]
    else:
        other_messages = messages
        
    current_tokens = estimate_tokens(system_msg.content) if system_msg else 0
    trimmed = []
    
    # Process from newest to oldest
    for msg in reversed(other_messages):
        msg_tokens = estimate_tokens(msg.content)
        if current_tokens + msg_tokens > max_tokens:
            break
        trimmed.insert(0, msg)
        current_tokens += msg_tokens
        
    if system_msg:
        return [system_msg] + trimmed
    return trimmed

def sanitize_messages(messages: List[BaseMessage]) -> List[BaseMessage]:
    """
    Ensure all messages have string content and tool calls are correctly sequenced.
    Also trims messages to fit context limits.
    """
    if not messages:
        return []

    # 0. Trim messages first (conservative 100k limit to leave room for system prompt and tools)
    messages = trim_messages(messages, max_tokens=100000)

    # 1. First pass: basic content sanitization and collect tool responses
    raw_sanitized = []
    tool_responses = {}
    
    for msg in messages:
        content = msg.content
        if content is None:
            content = ""
        elif isinstance(content, (list, dict)):
            try:
                content = json.dumps(content, ensure_ascii=False)
            except:
                content = str(content)
        else:
            content = str(content)
            
        if isinstance(msg, ToolMessage):
            new_msg = ToolMessage(
                content=content,
                tool_call_id=msg.tool_call_id,
                id=msg.id,
                name=msg.name,
                artifact=getattr(msg, 'artifact', None)
            )
            tool_responses[msg.tool_call_id] = new_msg
            raw_sanitized.append(new_msg)
        elif isinstance(msg, AIMessage):
            new_msg = AIMessage(
                content=content,
                tool_calls=msg.tool_calls,
                id=msg.id,
                name=msg.name
            )
            raw_sanitized.append(new_msg)
        else:
            # Human, System, etc.
            if hasattr(msg, "copy"):
                new_msg = msg.copy(update={"content": content})
            else:
                new_msg = msg
            raw_sanitized.append(new_msg)

    # 2. Second pass: reorder and filter to ensure valid sequences
    final_messages = []
    processed_tool_ids = set()

    for msg in raw_sanitized:
        if isinstance(msg, ToolMessage):
            # Skip tool messages here; they will be pulled in by their parent AIMessage
            continue
            
        if isinstance(msg, AIMessage) and msg.tool_calls:
            # Find which tool calls actually have responses in the history
            valid_tool_calls = []
            for tc in msg.tool_calls:
                tc_id = tc.get('id')
                if tc_id in tool_responses:
                    valid_tool_calls.append(tc)
            
            if valid_tool_calls:
                # If all tool calls have responses, we keep the sequence
                if len(valid_tool_calls) == len(msg.tool_calls):
                    final_messages.append(msg)
                    for tc in msg.tool_calls:
                        final_messages.append(tool_responses[tc['id']])
                        processed_tool_ids.add(tc['id'])
                else:
                    # Partial responses - DeepSeek hates this. 
                    # Strip all tool calls and treat as regular AIMessage.
                    if msg.content or not final_messages:
                        new_msg = AIMessage(content=msg.content, tool_calls=[], id=msg.id)
                        final_messages.append(new_msg)
            else:
                # No responses found for any tool calls in this AIMessage.
                # Strip the tool calls to avoid 400 error.
                if msg.content:
                    new_msg = AIMessage(content=msg.content, tool_calls=[], id=msg.id)
                    final_messages.append(new_msg)
        else:
            # Regular message or AIMessage without tool calls
            final_messages.append(msg)

    return final_messages
