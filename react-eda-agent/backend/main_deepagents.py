#!/usr/bin/env python3
"""
Enhanced FastAPI Backend using DeepAgents Framework
"""

import sys
import os
sys.path.append('/home/ec2-user/vikash/agent_vinod')

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, List, Any, Optional
import json
import uuid
from datetime import datetime
import shutil
from pathlib import Path

# Import the DeepAgents EDA agent
from deepagents_eda_agent import DeepAgentsEDAAgent

app = FastAPI(title="DeepAgents EDA API", version="3.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Data models
class ModelConfig(BaseModel):
    model_name: str = "anthropic.claude-3-haiku-20240307-v1:0"
    temperature: float = 0.7
    max_tokens: int = 2000
    top_p: float = 0.9

class ChatMessage(BaseModel):
    role: str
    content: str
    timestamp: str

class ChatSession(BaseModel):
    session_id: str
    title: str
    messages: List[ChatMessage]
    created_at: str
    updated_at: str
    model_settings: ModelConfig
    files: List[str] = []

class SendMessageRequest(BaseModel):
    session_id: str
    message: str
    files: Optional[List[str]] = None

class SendMessageResponse(BaseModel):
    message: ChatMessage
    error: Optional[str] = None

# Global storage
sessions: Dict[str, ChatSession] = {}
uploaded_files: Dict[str, str] = {}

# Create uploads directory
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

# API Routes
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "framework": "DeepAgents",
        "version": "3.0.0"
    }

@app.get("/models")
async def get_available_models():
    models = [
        "anthropic.claude-3-haiku-20240307-v1:0",
        "anthropic.claude-3-sonnet-20240229-v1:0",
        "anthropic.claude-3-opus-20240229-v1:0",
        "anthropic.claude-3-5-sonnet-20240620-v1:0",
        "us.anthropic.claude-3-5-haiku-20241022-v1:0",
        "amazon.titan-text-express-v1",
        "amazon.titan-text-lite-v1"
    ]
    return {"models": models}

@app.post("/sessions")
async def create_session(model_config: ModelConfig = None):
    if model_config is None:
        model_config = ModelConfig()
    
    session_id = str(uuid.uuid4())
    now = datetime.now().isoformat()
    
    session = ChatSession(
        session_id=session_id,
        title="New DeepAgents EDA Session",
        messages=[],
        created_at=now,
        updated_at=now,
        model_settings=model_config,
        files=[]
    )
    
    sessions[session_id] = session
    return {"session_id": session_id, "session": session}

@app.get("/sessions")
async def list_sessions():
    session_summaries = []
    for session in sessions.values():
        session_summaries.append({
            "session_id": session.session_id,
            "title": session.title,
            "created_at": session.created_at,
            "message_count": len(session.messages)
        })
    
    return {"sessions": session_summaries}

@app.get("/sessions/{session_id}")
async def get_session(session_id: str):
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return sessions[session_id]

@app.delete("/sessions/{session_id}")
async def delete_session(session_id: str):
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    del sessions[session_id]
    return {"message": "Session deleted successfully"}

@app.post("/sessions/{session_id}/messages")
async def send_message(session_id: str, request: SendMessageRequest):
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = sessions[session_id]
    
    # Add user message
    user_message = ChatMessage(
        role="user",
        content=request.message,
        timestamp=datetime.now().isoformat()
    )
    session.messages.append(user_message)
    
    # Process with DeepAgents EDA agent
    try:
        # Create agent instance
        agent = DeepAgentsEDAAgent({
            'model_name': session.model_settings.model_name,
            'temperature': session.model_settings.temperature,
            'max_tokens': session.model_settings.max_tokens
        })
        
        # Convert file names to full paths
        file_paths = []
        if request.files:
            for filename in request.files:
                if filename in uploaded_files:
                    file_paths.append(uploaded_files[filename])
                    if filename not in session.files:
                        session.files.append(filename)
        
        # Process the request
        response_data = agent.process_request(request.message, file_paths)
        
        # Format response for UI
        if response_data.get("success", False):
            response_content = agent.format_response_for_ui(response_data)
        else:
            response_content = f"❌ **Error:** {response_data.get('error', 'Unknown error occurred')}"
        
        # Add assistant message
        assistant_message = ChatMessage(
            role="assistant",
            content=response_content,
            timestamp=datetime.now().isoformat()
        )
        session.messages.append(assistant_message)
        session.updated_at = datetime.now().isoformat()
        
        # Update session title
        if len(session.messages) == 2:
            session.title = request.message[:50] + "..." if len(request.message) > 50 else request.message
        
        return SendMessageResponse(message=assistant_message)
        
    except Exception as e:
        error_message = f"Error processing message with DeepAgents: {str(e)}"
        assistant_message = ChatMessage(
            role="assistant",
            content=f"❌ **DeepAgents Error:** {error_message}",
            timestamp=datetime.now().isoformat()
        )
        session.messages.append(assistant_message)
        
        return SendMessageResponse(message=assistant_message, error=error_message)

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    try:
        file_id = str(uuid.uuid4())
        file_extension = Path(file.filename).suffix
        unique_filename = f"{file_id}{file_extension}"
        file_path = UPLOAD_DIR / unique_filename
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        uploaded_files[file.filename] = str(file_path)
        
        return {
            "filename": file.filename,
            "file_path": str(file_path),
            "size": file_path.stat().st_size,
            "uploaded_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"File upload failed: {str(e)}")

@app.get("/files")
async def list_files():
    files = []
    for filename, file_path in uploaded_files.items():
        if os.path.exists(file_path):
            stat = os.stat(file_path)
            files.append({
                "filename": filename,
                "path": file_path,
                "size": stat.st_size,
                "modified": datetime.fromtimestamp(stat.st_mtime).isoformat()
            })
    
    return {"files": files}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=3001)
