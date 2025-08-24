#!/usr/bin/env python3
"""
Improved EDA Backend with Robust File Upload Handling
"""

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, List, Any, Optional
import json
import uuid
from datetime import datetime
import shutil
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import io
import sys
import os
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Models
class ModelConfig(BaseModel):
    model_name: str = "anthropic.claude-3-haiku-20240307-v1:0"
    temperature: float = 0.7
    max_tokens: int = 2000

class ChatMessage(BaseModel):
    role: str
    content: str
    timestamp: str = None
    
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
    files: List[FileUpload] = []  # Changed to store FileUpload objects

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

class SendMessageResponse(BaseModel):
    message: ChatMessage
    error: Optional[str] = None

app = FastAPI(title="Improved EDA API", version="1.0.0")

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
uploaded_files: Dict[str, FileUpload] = {}  # Changed to store FileUpload objects

# Create uploads directory
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

class ImprovedEDAAgent:
    """Improved EDA Agent with better file handling"""
    
    def __init__(self):
        self.supported_formats = ['.csv', '.xlsx', '.xls', '.json', '.parquet', '.tsv']
    
    def analyze_data(self, file_uploads: List[FileUpload], user_message: str) -> str:
        """Analyze data files and return comprehensive EDA results"""
        try:
            logger.info(f"Starting analysis of {len(file_uploads)} files")
            
            analysis_results = []
            analysis_results.append("# 📊 **Comprehensive EDA Analysis Results**\n")
            
            for file_upload in file_uploads:
                file_path = file_upload.file_path
                filename = file_upload.filename
                
                logger.info(f"Analyzing file: {filename} at {file_path}")
                
                if not os.path.exists(file_path):
                    analysis_results.append(f"❌ **Error**: File {filename} not found at {file_path}\n")
                    continue
                
                try:
                    # Load data based on file extension
                    file_ext = Path(filename).suffix.lower()
                    
                    if file_ext == '.csv':
                        df = pd.read_csv(file_path)
                    elif file_ext in ['.xlsx', '.xls']:
                        df = pd.read_excel(file_path)
                    elif file_ext == '.json':
                        df = pd.read_json(file_path)
                    elif file_ext == '.parquet':
                        df = pd.read_parquet(file_path)
                    elif file_ext == '.tsv':
                        df = pd.read_csv(file_path, sep='\t')
                    else:
                        analysis_results.append(f"❌ **Error**: Unsupported file format {file_ext} for {filename}\n")
                        continue
                    
                    # Perform comprehensive analysis
                    analysis_results.append(f"\n## 📁 **Analysis of {filename}**\n")
                    analysis_results.append(f"**File Size**: {file_upload.size} bytes\n")
                    analysis_results.append(f"**Uploaded**: {file_upload.uploaded_at}\n\n")
                    
                    # Basic info
                    analysis_results.append("### 📋 **Dataset Overview**\n")
                    analysis_results.append(f"- **Shape**: {df.shape[0]} rows × {df.shape[1]} columns\n")
                    analysis_results.append(f"- **Memory Usage**: {df.memory_usage(deep=True).sum() / 1024:.2f} KB\n\n")
                    
                    # Column info
                    analysis_results.append("### 🏷️ **Column Information**\n")
                    analysis_results.append("```\n")
                    for col in df.columns:
                        dtype = str(df[col].dtype)
                        null_count = df[col].isnull().sum()
                        null_pct = (null_count / len(df)) * 100
                        analysis_results.append(f"{col:<20} | {dtype:<10} | {null_count:>6} nulls ({null_pct:>5.1f}%)\n")
                    analysis_results.append("```\n\n")
                    
                    # Statistical summary for numeric columns
                    numeric_cols = df.select_dtypes(include=[np.number]).columns
                    if len(numeric_cols) > 0:
                        analysis_results.append("### 📊 **Statistical Summary (Numeric Columns)**\n")
                        analysis_results.append("```\n")
                        stats = df[numeric_cols].describe()
                        analysis_results.append(stats.to_string())
                        analysis_results.append("\n```\n\n")
                    
                    # Missing values analysis
                    missing_data = df.isnull().sum()
                    if missing_data.sum() > 0:
                        analysis_results.append("### 🔍 **Missing Values Analysis**\n")
                        analysis_results.append("```\n")
                        for col, missing in missing_data[missing_data > 0].items():
                            pct = (missing / len(df)) * 100
                            analysis_results.append(f"{col}: {missing} missing ({pct:.1f}%)\n")
                        analysis_results.append("```\n\n")
                    
                    # Data types and unique values
                    analysis_results.append("### 🎯 **Data Quality Insights**\n")
                    for col in df.columns:
                        unique_count = df[col].nunique()
                        total_count = len(df)
                        if unique_count == total_count:
                            analysis_results.append(f"- **{col}**: All values are unique (potential ID column)\n")
                        elif unique_count == 1:
                            analysis_results.append(f"- **{col}**: Only one unique value (constant column)\n")
                        elif unique_count < 10 and df[col].dtype == 'object':
                            analysis_results.append(f"- **{col}**: {unique_count} categories - {list(df[col].unique())}\n")
                    
                    analysis_results.append("\n")
                    
                    # Sample data
                    analysis_results.append("### 👀 **Sample Data (First 5 rows)**\n")
                    analysis_results.append("```\n")
                    analysis_results.append(df.head().to_string())
                    analysis_results.append("\n```\n\n")
                    
                except Exception as e:
                    logger.error(f"Error analyzing file {filename}: {str(e)}")
                    analysis_results.append(f"❌ **Error analyzing {filename}**: {str(e)}\n\n")
            
            # Add user message context
            if user_message and user_message.strip():
                analysis_results.append(f"### 💬 **User Request**\n{user_message}\n\n")
            
            # Add recommendations
            analysis_results.append("### 💡 **Next Steps & Recommendations**\n")
            analysis_results.append("- Review missing values and decide on handling strategy\n")
            analysis_results.append("- Check for outliers in numeric columns\n")
            analysis_results.append("- Consider correlation analysis between numeric variables\n")
            analysis_results.append("- Explore categorical variables for insights\n")
            analysis_results.append("- Ask me specific questions about the data for deeper analysis!\n")
            
            return "".join(analysis_results)
            
        except Exception as e:
            logger.error(f"Error in analyze_data: {str(e)}")
            return f"❌ **Analysis Error**: {str(e)}"

# API Routes
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0",
        "message": "Improved EDA Backend with Robust File Handling"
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
            if os.path.exists(file_upload.file_path):
                os.remove(file_upload.file_path)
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
    logger.info(f"Files in session: {[f.filename for f in session.files]}")
    
    try:
        # Add user message
        user_message = ChatMessage(role="user", content=request.message)
        session.messages.append(user_message)
        
        # Get file uploads for analysis
        file_uploads_for_analysis = []
        
        if request.files:
            logger.info(f"Processing {len(request.files)} files from request")
            for filename in request.files:
                # Find the file in uploaded_files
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
        
        # Perform analysis
        if file_uploads_for_analysis:
            logger.info(f"Analyzing {len(file_uploads_for_analysis)} files")
            agent = ImprovedEDAAgent()
            response_content = agent.analyze_data(file_uploads_for_analysis, request.message)
        else:
            logger.info("No files available for analysis")
            response_content = """# 📊 **EDA Agent Ready**

Please upload a data file (CSV, Excel, JSON, or Parquet) to begin analysis.

I will provide:
- ✅ **Real data analysis with actual statistics**
- 📊 **Comprehensive dataset overview**
- 🔍 **Missing values and data quality analysis**
- 🎯 **Column-by-column insights**
- 💡 **Data-driven recommendations**

Upload your file and ask me to analyze it!"""
        
        # Add assistant message
        assistant_message = ChatMessage(
            role="assistant",
            content=response_content
        )
        session.messages.append(assistant_message)
        session.updated_at = datetime.now().isoformat()
        
        logger.info("Message processed successfully")
        return SendMessageResponse(message=assistant_message)
        
    except Exception as e:
        logger.error(f"Error processing message: {str(e)}")
        error_message = ChatMessage(
            role="assistant",
            content=f"❌ **Error**: {str(e)}"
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
        if os.path.exists(file_upload.file_path):
            files.append(file_upload.dict())
    return {"files": files}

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
