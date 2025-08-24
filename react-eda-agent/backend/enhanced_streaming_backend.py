#!/usr/bin/env python3
"""
Enhanced EDA Backend with Deep Agents and Streaming Tool Calls
"""

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Dict, List, Any, Optional
import json
import uuid
from datetime import datetime
import shutil
from pathlib import Path
import asyncio
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import our enhanced components
from agents.deep_eda_agent import deep_eda_agent
from streaming.stream_handler import stream_handler

# Models
class ModelConfig(BaseModel):
    model_name: str = "anthropic.claude-3-haiku-20240307-v1:0"
    temperature: float = 0.7
    max_tokens: int = 4000

class ChatMessage(BaseModel):
    role: str
    content: str
    timestamp: str = None
    metadata: Optional[Dict[str, Any]] = None
    
    def __init__(self, **data):
        if 'timestamp' not in data:
            data['timestamp'] = datetime.now().isoformat()
        super().__init__(**data)

class FileUpload(BaseModel):
    filename: str
    file_path: str
    size: int
    uploaded_at: str

class ChatSession(BaseModel):
    session_id: str
    title: str = "New EDA Analysis"
    messages: List[ChatMessage] = []
    created_at: str
    updated_at: str
    model_settings: ModelConfig
    files: List[FileUpload] = []

class SessionSummary(BaseModel):
    session_id: str
    title: str
    created_at: str
    updated_at: str
    message_count: int
    file_count: int

class SendMessageRequest(BaseModel):
    session_id: str
    message: str
    files: Optional[List[str]] = None
    stream: Optional[bool] = True

class SendMessageResponse(BaseModel):
    message: ChatMessage
    error: Optional[str] = None

app = FastAPI(title="Enhanced EDA API with Deep Agents", version="2.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global storage
sessions: Dict[str, ChatSession] = {}
uploaded_files: Dict[str, FileUpload] = {}

# Create uploads directory
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

# API Routes
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "2.0.0",
        "message": "Enhanced EDA Backend with Deep Agents and Streaming",
        "features": [
            "deep_agent_architecture",
            "streaming_tool_calls",
            "comprehensive_analysis",
            "real_time_visualizations"
        ]
    }

@app.get("/models")
async def get_available_models():
    return {
        "models": [
            "anthropic.claude-3-haiku-20240307-v1:0",
            "anthropic.claude-3-sonnet-20240229-v1:0",
            "anthropic.claude-3-opus-20240229-v1:0"
        ]
    }

@app.post("/sessions")
async def create_session(model_config: Optional[ModelConfig] = None):
    if model_config is None:
        model_config = ModelConfig()
    
    session_id = str(uuid.uuid4())
    now = datetime.now().isoformat()
    
    session = ChatSession(
        session_id=session_id,
        created_at=now,
        updated_at=now,
        model_settings=model_config,
        files=[]
    )
    
    sessions[session_id] = session
    logger.info(f"Created session: {session_id}")
    
    return {"session_id": session_id, "session": session}

@app.get("/sessions")
async def list_sessions():
    session_summaries = []
    for session in sessions.values():
        summary = SessionSummary(
            session_id=session.session_id,
            title=session.title,
            created_at=session.created_at,
            updated_at=session.updated_at,
            message_count=len(session.messages),
            file_count=len(session.files)
        )
        session_summaries.append(summary)
    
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
    
    # Clean up session files
    session = sessions[session_id]
    for file_upload in session.files:
        try:
            if Path(file_upload.file_path).exists():
                Path(file_upload.file_path).unlink()
                logger.info(f"Deleted file: {file_upload.file_path}")
        except Exception as e:
            logger.error(f"Error deleting file {file_upload.file_path}: {e}")
    
    del sessions[session_id]
    logger.info(f"Deleted session: {session_id}")
    return {"message": "Session deleted successfully"}

@app.post("/sessions/{session_id}/messages")
async def send_message(session_id: str, request: SendMessageRequest):
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = sessions[session_id]
    
    logger.info(f"Processing message for session {session_id}")
    logger.info(f"Message: {request.message[:100]}...")
    logger.info(f"Files in request: {request.files}")
    logger.info(f"Streaming enabled: {request.stream}")
    
    try:
        # Add user message
        user_message = ChatMessage(role="user", content=request.message)
        session.messages.append(user_message)
        
        # Get file uploads for analysis
        file_uploads_for_analysis = []
        
        if request.files:
            logger.info(f"Processing {len(request.files)} files from request")
            for filename in request.files:
                if filename in uploaded_files:
                    file_upload = uploaded_files[filename]
                    file_uploads_for_analysis.append(file_upload)
                    
                    # Add to session if not already there
                    if not any(f.filename == filename for f in session.files):
                        session.files.append(file_upload)
                        logger.info(f"Added file to session: {filename}")
                else:
                    logger.warning(f"File {filename} not found in uploaded_files")
        
        # Use session files if no files in request
        if not file_uploads_for_analysis and session.files:
            file_uploads_for_analysis = session.files
            logger.info(f"Using session files: {[f.filename for f in file_uploads_for_analysis]}")
        
        # Check if streaming is requested
        if request.stream and file_uploads_for_analysis:
            # Return streaming response
            file_paths = [f.file_path for f in file_uploads_for_analysis]
            
            async def generate_stream():
                try:
                    # Generate streaming analysis
                    async for event in deep_eda_agent.analyze_with_streaming(
                        file_paths, request.message, session_id
                    ):
                        yield f"data: {event.to_json()}\n\n"
                        await asyncio.sleep(0.1)  # Small delay for better UX
                    
                    # Send final completion event
                    yield f"data: {json.dumps({'type': 'complete', 'session_id': session_id})}\n\n"
                    
                except Exception as e:
                    logger.error(f"Streaming error: {e}")
                    error_event = {
                        'type': 'error',
                        'data': {'error': str(e), 'session_id': session_id}
                    }
                    yield f"data: {json.dumps(error_event)}\n\n"
            
            return StreamingResponse(
                generate_stream(),
                media_type="text/event-stream",
                headers={
                    "Cache-Control": "no-cache",
                    "Connection": "keep-alive",
                    "Access-Control-Allow-Origin": "*",
                    "Access-Control-Allow-Headers": "*",
                }
            )
        
        else:
            # Non-streaming response (fallback or no files)
            if file_uploads_for_analysis:
                # Perform comprehensive analysis
                file_paths = [f.file_path for f in file_uploads_for_analysis]
                
                # Collect all streaming events into a single response
                analysis_events = []
                async for event in deep_eda_agent.analyze_with_streaming(
                    file_paths, request.message, session_id
                ):
                    analysis_events.append(event)
                
                # Extract final content from events
                content_parts = []
                for event in analysis_events:
                    if event.type == "content":
                        content_parts.append(event.data.get("content", ""))
                    elif event.type == "tool_result":
                        content_parts.append(f"✅ {event.data.get('result', '')}")
                
                response_content = "\n".join(content_parts) if content_parts else "Analysis completed successfully."
                
            else:
                logger.info("No files available for analysis")
                response_content = """# 📊 **Enhanced EDA Agent Ready**

Please upload a data file (CSV, Excel, JSON, or Parquet) to begin comprehensive analysis.

## 🚀 **New Features Available:**
- ✅ **Deep Agent Architecture** with specialized sub-agents
- 📊 **Real-time Streaming Analysis** with live tool calls
- 🎨 **Advanced Visualizations** with interactive charts
- 💡 **AI-Powered Insights** and recommendations
- 🔍 **Comprehensive Statistical Analysis**
- 📈 **Professional Data Quality Assessment**

Upload your file and ask me to analyze it for a comprehensive EDA experience!"""
            
            # Add assistant message
            assistant_message = ChatMessage(
                role="assistant",
                content=response_content,
                metadata={
                    "analysis_type": "comprehensive" if file_uploads_for_analysis else "welcome",
                    "files_analyzed": len(file_uploads_for_analysis),
                    "streaming_available": True
                }
            )
            session.messages.append(assistant_message)
            session.updated_at = datetime.now().isoformat()
            
            logger.info("Message processed successfully")
            return SendMessageResponse(message=assistant_message)
        
    except Exception as e:
        logger.error(f"Error processing message: {str(e)}")
        error_message = ChatMessage(
            role="assistant",
            content=f"❌ **Error**: {str(e)}",
            metadata={"error": True, "error_type": "processing_error"}
        )
        session.messages.append(error_message)
        return SendMessageResponse(message=error_message, error=str(e))

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    try:
        logger.info(f"Uploading file: {file.filename}")
        
        file_id = str(uuid.uuid4())
        file_extension = Path(file.filename).suffix
        unique_filename = f"{file_id}{file_extension}"
        file_path = UPLOAD_DIR / unique_filename
        
        # Save file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Create FileUpload object
        file_upload = FileUpload(
            filename=file.filename,
            file_path=str(file_path),
            size=file_path.stat().st_size,
            uploaded_at=datetime.now().isoformat()
        )
        
        # Store in global uploaded_files
        uploaded_files[file.filename] = file_upload
        
        logger.info(f"File uploaded successfully: {file.filename} -> {file_path}")
        
        return file_upload.dict()
        
    except Exception as e:
        logger.error(f"File upload failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"File upload failed: {str(e)}")

@app.get("/files")
async def list_files():
    files = []
    for file_upload in uploaded_files.values():
        if Path(file_upload.file_path).exists():
            files.append(file_upload.dict())
    return {"files": files}

@app.post("/sessions/{session_id}/stream/stop")
async def stop_stream(session_id: str):
    """Stop an active stream for a session"""
    try:
        stream_handler.stop_stream(session_id)
        return {"message": f"Stream stopped for session {session_id}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to stop stream: {str(e)}")

@app.get("/sessions/{session_id}/stream/status")
async def get_stream_status(session_id: str):
    """Get streaming status for a session"""
    is_streaming = stream_handler.is_streaming(session_id)
    return {
        "session_id": session_id,
        "is_streaming": is_streaming,
        "timestamp": datetime.now().isoformat()
    }

@app.get("/debug/agents")
async def debug_agents():
    """Debug endpoint to check agent status"""
    return {
        "deep_eda_agent": {
            "name": deep_eda_agent.name,
            "description": deep_eda_agent.description,
            "sub_agents": list(deep_eda_agent.sub_agents.keys())
        },
        "stream_handler": {
            "active_streams": len(stream_handler.active_streams),
            "streaming_sessions": list(stream_handler.active_streams.keys())
        }
    }

@app.get("/debug/cors")
async def debug_cors():
    return {
        "message": "CORS test successful",
        "timestamp": datetime.now().isoformat(),
        "headers_received": "Check browser network tab"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
