#!/usr/bin/env python3
"""
Streaming Handler for Real-time Tool Calls and Responses
"""

import json
import asyncio
from typing import AsyncGenerator, Dict, Any, List, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

@dataclass
class StreamEvent:
    """Represents a streaming event"""
    type: str  # 'thinking', 'tool_call', 'tool_result', 'content', 'error', 'complete'
    data: Dict[str, Any]
    timestamp: str = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now().isoformat()
    
    def to_json(self) -> str:
        return json.dumps(asdict(self))

class StreamHandler:
    """Handles streaming of agent responses with tool calls"""
    
    def __init__(self):
        self.active_streams: Dict[str, bool] = {}
    
    async def stream_thinking(self, session_id: str, thought: str) -> StreamEvent:
        """Stream agent thinking process"""
        return StreamEvent(
            type="thinking",
            data={
                "session_id": session_id,
                "thought": thought,
                "status": "processing"
            }
        )
    
    async def stream_tool_call(self, session_id: str, tool_name: str, parameters: Dict[str, Any]) -> StreamEvent:
        """Stream tool call initiation"""
        return StreamEvent(
            type="tool_call",
            data={
                "session_id": session_id,
                "tool_name": tool_name,
                "parameters": parameters,
                "status": "calling"
            }
        )
    
    async def stream_tool_result(self, session_id: str, tool_name: str, result: Any, success: bool = True) -> StreamEvent:
        """Stream tool execution result"""
        return StreamEvent(
            type="tool_result",
            data={
                "session_id": session_id,
                "tool_name": tool_name,
                "result": result,
                "success": success,
                "status": "completed"
            }
        )
    
    async def stream_content(self, session_id: str, content: str, is_partial: bool = True) -> StreamEvent:
        """Stream content generation"""
        return StreamEvent(
            type="content",
            data={
                "session_id": session_id,
                "content": content,
                "is_partial": is_partial,
                "status": "generating"
            }
        )
    
    async def stream_error(self, session_id: str, error: str, error_type: str = "general") -> StreamEvent:
        """Stream error information"""
        return StreamEvent(
            type="error",
            data={
                "session_id": session_id,
                "error": error,
                "error_type": error_type,
                "status": "error"
            }
        )
    
    async def stream_complete(self, session_id: str, final_response: str, metadata: Dict[str, Any] = None) -> StreamEvent:
        """Stream completion event"""
        return StreamEvent(
            type="complete",
            data={
                "session_id": session_id,
                "final_response": final_response,
                "metadata": metadata or {},
                "status": "complete"
            }
        )
    
    async def generate_stream(self, session_id: str, agent_response_generator) -> AsyncGenerator[str, None]:
        """Generate streaming response from agent"""
        try:
            self.active_streams[session_id] = True
            
            async for event in agent_response_generator:
                if not self.active_streams.get(session_id, False):
                    break
                
                # Format as Server-Sent Events
                yield f"data: {event.to_json()}\n\n"
                
                # Small delay to prevent overwhelming the client
                await asyncio.sleep(0.01)
            
        except Exception as e:
            logger.error(f"Error in stream generation: {e}")
            error_event = await self.stream_error(session_id, str(e), "stream_error")
            yield f"data: {error_event.to_json()}\n\n"
        
        finally:
            self.active_streams[session_id] = False
            # Send completion event
            complete_event = await self.stream_complete(session_id, "Stream completed")
            yield f"data: {complete_event.to_json()}\n\n"
    
    def stop_stream(self, session_id: str):
        """Stop an active stream"""
        self.active_streams[session_id] = False
    
    def is_streaming(self, session_id: str) -> bool:
        """Check if a session is currently streaming"""
        return self.active_streams.get(session_id, False)

# Global stream handler instance
stream_handler = StreamHandler()
