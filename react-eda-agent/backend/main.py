"""
FastAPI Middleware for React EDA Agent
Connects React frontend to the deep agent framework
"""

from fastapi import FastAPI, HTTPException, UploadFile, File, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import os
import sys
import json
import uuid
import asyncio
from typing import Dict, Any, List, Optional, Union
from datetime import datetime
import traceback
from pathlib import Path
import shutil

# Add the deep agent framework to the path
sys.path.append('/home/ec2-user/vikash/agent_vinod/deepagents-framework')

from core.graph import create_deep_agent
from core.model_bedrock import get_bedrock_model, list_available_models
from core.tools import (
    write_todos, write_file, read_file, ls, edit_file, think, 
    execute_code, register_file, python_repl, read_image, 
    undo_edit, get_data_dictionary
)
from core.state import DeepAgentState
from core.sub_agent import SubAgent

# Initialize FastAPI app
app = FastAPI(title="EDA Agent API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variables
active_sessions: Dict[str, Dict[str, Any]] = {}
upload_dir = Path("/home/ec2-user/vikash/agent_vinod/react-eda-agent/uploads")
upload_dir.mkdir(exist_ok=True)

# Pydantic models
class ChatMessage(BaseModel):
    role: str
    content: str
    timestamp: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None

class ChatSession(BaseModel):
    session_id: str
    title: str
    messages: List[ChatMessage]
    created_at: str
    updated_at: str
    model_config: Optional[Dict[str, Any]] = None

class SendMessageRequest(BaseModel):
    session_id: str
    message: str
    files: Optional[List[str]] = None

class ModelConfig(BaseModel):
    model_name: str
    temperature: float = 0.7
    max_tokens: int = 2000
    top_p: float = 0.9

# Sub-agents configuration
EDA_SUB_AGENTS = [
    SubAgent(
        name="data_analyst",
        description="Specialized in data analysis, statistics, and exploratory data analysis",
        prompt="You are a data analyst expert. Focus on statistical analysis, data exploration, and insights generation.",
        tools=["python_repl", "read_file", "register_file", "get_data_dictionary", "execute_code"]
    ),
    SubAgent(
        name="visualization_expert", 
        description="Creates charts, plots, and visual representations of data",
        prompt="You are a data visualization expert. Create clear, informative visualizations using matplotlib, seaborn, and plotly.",
        tools=["python_repl", "execute_code", "write_file"]
    ),
    SubAgent(
        name="data_engineer",
        description="Handles data cleaning, preprocessing, and transformation",
        prompt="You are a data engineering expert. Focus on data cleaning, preprocessing, ETL operations, and data quality.",
        tools=["python_repl", "read_file", "write_file", "register_file", "execute_code"]
    ),
    SubAgent(
        name="ml_specialist",
        description="Machine learning model development and evaluation",
        prompt="You are a machine learning specialist. Focus on model development, feature engineering, and ML insights.",
        tools=["python_repl", "execute_code", "write_file", "get_data_dictionary"]
    )
]

def create_eda_agent(model_config: ModelConfig):
    """Create an EDA agent with the specified model configuration"""
    try:
        # Get the model
        model = get_bedrock_model(
            model_name=model_config.model_name,
            temperature=model_config.temperature,
            max_tokens=model_config.max_tokens
        )
        
        # Create the deep agent with EDA sub-agents
        agent = create_deep_agent(
            model=model,
            subagents=EDA_SUB_AGENTS,
            tools=[
                write_todos, write_file, read_file, ls, edit_file, think,
                execute_code, register_file, python_repl, read_image,
                undo_edit, get_data_dictionary
            ]
        )
        
        return agent
    except Exception as e:
        print(f"Error creating agent: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to create agent: {str(e)}")

@app.get("/")
async def root():
    return {"message": "EDA Agent API is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.get("/models")
async def get_available_models():
    """Get list of available Bedrock models"""
    try:
        models = list_available_models()
        return {"models": models}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/sessions")
async def create_session(model_config: Optional[ModelConfig] = None):
    """Create a new chat session"""
    session_id = str(uuid.uuid4())
    
    if model_config is None:
        model_config = ModelConfig(model_name="anthropic.claude-3-haiku-20240307-v1:0")
    
    session = ChatSession(
        session_id=session_id,
        title="New EDA Session",
        messages=[],
        created_at=datetime.now().isoformat(),
        updated_at=datetime.now().isoformat(),
        model_config=model_config.dict()
    )
    
    # Create agent for this session
    try:
        agent = create_eda_agent(model_config)
        active_sessions[session_id] = {
            "session": session,
            "agent": agent,
            "state": DeepAgentState(messages=[])
        }
        
        return {"session_id": session_id, "session": session}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create session: {str(e)}")

@app.get("/sessions/{session_id}")
async def get_session(session_id: str):
    """Get session details"""
    if session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return active_sessions[session_id]["session"]

@app.get("/sessions")
async def list_sessions():
    """List all active sessions"""
    sessions = []
    for session_id, session_data in active_sessions.items():
        sessions.append({
            "session_id": session_id,
            "title": session_data["session"].title,
            "created_at": session_data["session"].created_at,
            "message_count": len(session_data["session"].messages)
        })
    return {"sessions": sessions}

@app.post("/sessions/{session_id}/messages")
async def send_message(session_id: str, request: SendMessageRequest):
    """Send a message to the agent"""
    if session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session_data = active_sessions[session_id]
    session = session_data["session"]
    agent = session_data["agent"]
    state = session_data["state"]
    
    try:
        # Add user message to session
        user_message = ChatMessage(
            role="user",
            content=request.message,
            timestamp=datetime.now().isoformat()
        )
        session.messages.append(user_message)
        
        # Process files if provided
        file_context = ""
        if request.files:
            for file_path in request.files:
                if os.path.exists(file_path):
                    file_context += f"\nFile registered: {file_path}"
        
        # Prepare the message for the agent
        full_message = request.message
        if file_context:
            full_message += file_context
        
        # Update state with the new message
        state.messages.append({"role": "user", "content": full_message})
        
        # Get response from agent
        response = await asyncio.to_thread(agent.invoke, {"messages": state.messages})
        
        # Extract the assistant's response
        assistant_content = ""
        if "messages" in response and response["messages"]:
            last_message = response["messages"][-1]
            if hasattr(last_message, 'content'):
                assistant_content = last_message.content
            else:
                assistant_content = str(last_message)
        
        # Create assistant message
        assistant_message = ChatMessage(
            role="assistant",
            content=assistant_content,
            timestamp=datetime.now().isoformat(),
            metadata={
                "thinking": response.get("thinking", ""),
                "tool_calls": response.get("tool_calls", []),
                "sub_agent": response.get("sub_agent", "general-purpose")
            }
        )
        
        session.messages.append(assistant_message)
        session.updated_at = datetime.now().isoformat()
        
        # Update state
        state.messages = response.get("messages", state.messages)
        
        return {
            "message": assistant_message,
            "session_updated": True
        }
        
    except Exception as e:
        error_message = ChatMessage(
            role="assistant",
            content=f"I encountered an error: {str(e)}",
            timestamp=datetime.now().isoformat(),
            metadata={"error": True}
        )
        session.messages.append(error_message)
        
        return {
            "message": error_message,
            "error": str(e)
        }

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """Upload a file for analysis"""
    try:
        # Create unique filename
        file_id = str(uuid.uuid4())
        file_extension = Path(file.filename).suffix
        filename = f"{file_id}{file_extension}"
        file_path = upload_dir / filename
        
        # Save file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        return {
            "file_id": file_id,
            "filename": file.filename,
            "file_path": str(file_path),
            "size": file_path.stat().st_size
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"File upload failed: {str(e)}")

@app.get("/files")
async def list_files():
    """List uploaded files"""
    files = []
    for file_path in upload_dir.glob("*"):
        if file_path.is_file():
            files.append({
                "filename": file_path.name,
                "path": str(file_path),
                "size": file_path.stat().st_size,
                "modified": datetime.fromtimestamp(file_path.stat().st_mtime).isoformat()
            })
    return {"files": files}

@app.delete("/sessions/{session_id}")
async def delete_session(session_id: str):
    """Delete a session"""
    if session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    del active_sessions[session_id]
    return {"message": "Session deleted successfully"}

@app.websocket("/ws/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: str):
    """WebSocket endpoint for real-time communication"""
    await websocket.accept()
    
    if session_id not in active_sessions:
        await websocket.send_json({"error": "Session not found"})
        await websocket.close()
        return
    
    try:
        while True:
            # Wait for message from client
            data = await websocket.receive_json()
            
            if data.get("type") == "ping":
                await websocket.send_json({"type": "pong"})
                continue
            
            # Process message through the agent
            # This would be similar to the send_message endpoint
            # but with real-time streaming
            
            await websocket.send_json({
                "type": "message",
                "content": "WebSocket response placeholder"
            })
            
    except WebSocketDisconnect:
        print(f"WebSocket disconnected for session {session_id}")
    except Exception as e:
        print(f"WebSocket error: {e}")
        await websocket.close()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
