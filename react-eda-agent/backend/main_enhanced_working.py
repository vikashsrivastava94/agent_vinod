#!/usr/bin/env python3
"""
Enhanced FastAPI Backend with Proper EDA Agent Capabilities
Uses the restricted adaptive agent approach with tools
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
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
import shutil
from pathlib import Path
import io
import base64
import warnings
warnings.filterwarnings('ignore')

# Import bedrock integration
try:
    from bedrock_simple import invoke_bedrock_model
    BEDROCK_AVAILABLE = True
except ImportError:
    print("Bedrock integration not available")
    BEDROCK_AVAILABLE = False

app = FastAPI(title="Enhanced EDA Agent API", version="2.0.0")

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
data_cache: Dict[str, pd.DataFrame] = {}

# Create uploads directory
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

class ToolTracker:
    """Track tool executions for the agent"""
    
    def __init__(self):
        self.execution_log = []
        
    def log_execution(self, tool_name: str, purpose: str, result: Any = None, error: str = None):
        """Log a tool execution"""
        execution = {
            'tool_name': tool_name,
            'purpose': purpose,
            'result': str(result)[:500] if result else None,  # Truncate long results
            'error': error,
            'timestamp': datetime.now().isoformat()
        }
        self.execution_log.append(execution)
        return execution

class DataAnalysisTool:
    """Tool for data analysis operations"""
    
    def __init__(self, tracker: ToolTracker):
        self.tracker = tracker
    
    def load_data(self, file_path: str) -> pd.DataFrame:
        """Load data from file"""
        try:
            file_ext = Path(file_path).suffix.lower()
            
            if file_ext == '.csv':
                df = pd.read_csv(file_path)
            elif file_ext in ['.xlsx', '.xls']:
                df = pd.read_excel(file_path)
            elif file_ext == '.json':
                df = pd.read_json(file_path)
            elif file_ext == '.parquet':
                df = pd.read_parquet(file_path)
            else:
                raise ValueError(f"Unsupported file type: {file_ext}")
            
            # Cache the dataframe
            data_cache[file_path] = df
            
            self.tracker.log_execution(
                "load_data", 
                f"Loaded {file_ext} file with shape {df.shape}",
                f"Successfully loaded {df.shape[0]} rows and {df.shape[1]} columns"
            )
            
            return df
            
        except Exception as e:
            self.tracker.log_execution("load_data", f"Failed to load {file_path}", error=str(e))
            raise e
    
    def analyze_structure(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze data structure"""
        try:
            analysis = {
                'shape': df.shape,
                'columns': df.columns.tolist(),
                'dtypes': df.dtypes.to_dict(),
                'missing_values': df.isnull().sum().to_dict(),
                'memory_usage': df.memory_usage(deep=True).sum(),
                'numeric_columns': df.select_dtypes(include=['number']).columns.tolist(),
                'categorical_columns': df.select_dtypes(include=['object', 'category']).columns.tolist(),
                'datetime_columns': df.select_dtypes(include=['datetime']).columns.tolist()
            }
            
            self.tracker.log_execution(
                "analyze_structure",
                "Analyzed data structure",
                f"Found {len(analysis['numeric_columns'])} numeric and {len(analysis['categorical_columns'])} categorical columns"
            )
            
            return analysis
            
        except Exception as e:
            self.tracker.log_execution("analyze_structure", "Failed to analyze structure", error=str(e))
            raise e
    
    def generate_statistics(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Generate descriptive statistics"""
        try:
            stats = {
                'numeric_stats': df.describe().to_dict() if len(df.select_dtypes(include=['number']).columns) > 0 else {},
                'categorical_stats': {},
                'correlation_matrix': {}
            }
            
            # Categorical statistics
            cat_cols = df.select_dtypes(include=['object', 'category']).columns
            for col in cat_cols:
                stats['categorical_stats'][col] = {
                    'unique_count': df[col].nunique(),
                    'top_values': df[col].value_counts().head(5).to_dict(),
                    'missing_count': df[col].isnull().sum()
                }
            
            # Correlation matrix for numeric columns
            numeric_cols = df.select_dtypes(include=['number']).columns
            if len(numeric_cols) > 1:
                stats['correlation_matrix'] = df[numeric_cols].corr().to_dict()
            
            self.tracker.log_execution(
                "generate_statistics",
                "Generated descriptive statistics",
                f"Computed stats for {len(numeric_cols)} numeric and {len(cat_cols)} categorical columns"
            )
            
            return stats
            
        except Exception as e:
            self.tracker.log_execution("generate_statistics", "Failed to generate statistics", error=str(e))
            raise e
    
    def detect_outliers(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Detect outliers in numeric columns"""
        try:
            outliers = {}
            numeric_cols = df.select_dtypes(include=['number']).columns
            
            for col in numeric_cols:
                Q1 = df[col].quantile(0.25)
                Q3 = df[col].quantile(0.75)
                IQR = Q3 - Q1
                
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                
                outlier_mask = (df[col] < lower_bound) | (df[col] > upper_bound)
                outlier_count = outlier_mask.sum()
                
                outliers[col] = {
                    'count': int(outlier_count),
                    'percentage': float((outlier_count / len(df)) * 100),
                    'lower_bound': float(lower_bound),
                    'upper_bound': float(upper_bound)
                }
            
            self.tracker.log_execution(
                "detect_outliers",
                "Detected outliers in numeric columns",
                f"Found outliers in {len([k for k, v in outliers.items() if v['count'] > 0])} columns"
            )
            
            return outliers
            
        except Exception as e:
            self.tracker.log_execution("detect_outliers", "Failed to detect outliers", error=str(e))
            raise e

class VisualizationTool:
    """Tool for creating visualizations"""
    
    def __init__(self, tracker: ToolTracker):
        self.tracker = tracker
    
    def create_distribution_plots(self, df: pd.DataFrame) -> str:
        """Create distribution plots for numeric columns"""
        try:
            numeric_cols = df.select_dtypes(include=['number']).columns
            if len(numeric_cols) == 0:
                return "No numeric columns found for distribution plots"
            
            # Create plotly figure
            fig = go.Figure()
            
            for col in numeric_cols[:5]:  # Limit to first 5 columns
                fig.add_trace(go.Histogram(
                    x=df[col],
                    name=col,
                    opacity=0.7
                ))
            
            fig.update_layout(
                title="Distribution of Numeric Columns",
                xaxis_title="Value",
                yaxis_title="Frequency",
                barmode='overlay'
            )
            
            # Convert to HTML
            html_plot = fig.to_html(include_plotlyjs='cdn')
            
            self.tracker.log_execution(
                "create_distribution_plots",
                f"Created distribution plots for {len(numeric_cols)} columns",
                "Generated interactive histogram plots"
            )
            
            return html_plot
            
        except Exception as e:
            self.tracker.log_execution("create_distribution_plots", "Failed to create plots", error=str(e))
            return f"Error creating distribution plots: {str(e)}"
    
    def create_correlation_heatmap(self, df: pd.DataFrame) -> str:
        """Create correlation heatmap"""
        try:
            numeric_cols = df.select_dtypes(include=['number']).columns
            if len(numeric_cols) < 2:
                return "Need at least 2 numeric columns for correlation heatmap"
            
            corr_matrix = df[numeric_cols].corr()
            
            fig = go.Figure(data=go.Heatmap(
                z=corr_matrix.values,
                x=corr_matrix.columns,
                y=corr_matrix.columns,
                colorscale='RdBu',
                zmid=0,
                text=corr_matrix.round(2).values,
                texttemplate="%{text}",
                textfont={"size": 10}
            ))
            
            fig.update_layout(
                title="Correlation Heatmap",
                width=600,
                height=500
            )
            
            html_plot = fig.to_html(include_plotlyjs='cdn')
            
            self.tracker.log_execution(
                "create_correlation_heatmap",
                f"Created correlation heatmap for {len(numeric_cols)} columns",
                "Generated interactive correlation heatmap"
            )
            
            return html_plot
            
        except Exception as e:
            self.tracker.log_execution("create_correlation_heatmap", "Failed to create heatmap", error=str(e))
            return f"Error creating correlation heatmap: {str(e)}"

from enhanced_eda_agent import EnhancedEDAAgent

class EDAAgentWrapper:
    """Wrapper for the enhanced EDA agent"""
    
    def __init__(self, model_config: ModelConfig):
        self.model_config = model_config
        self.enhanced_agent = EnhancedEDAAgent({
            'model_name': model_config.model_name,
            'temperature': model_config.temperature,
            'max_tokens': model_config.max_tokens
        })
    
    def process_message(self, message: str, files: List[str] = None) -> str:
        """Process message using enhanced agent"""
        try:
            # Process with enhanced agent
            result = self.enhanced_agent.process_request(message, files)
            
            # Format response for UI
            response_parts = []
            
            # Add analysis summary
            if result.get('analysis_summary'):
                response_parts.append(result['analysis_summary'])
            
            # Add reasoning steps
            if result.get('reasoning_steps'):
                response_parts.append("\n## 🧠 **Agent Reasoning:**")
                for step in result['reasoning_steps']:
                    response_parts.append(f"**{step['step']}:** {step['reasoning']}")
            
            # Add tool calls
            if result.get('tool_calls'):
                response_parts.append("\n## 🔧 **Tool Executions:**")
                for i, tool_call in enumerate(result['tool_calls'], 1):
                    status = "✅" if tool_call['success'] else "❌"
                    response_parts.append(f"{i}. {status} **{tool_call['tool_name']}**")
                    response_parts.append(f"   - **Purpose:** {tool_call['purpose']}")
                    response_parts.append(f"   - **Reasoning:** {tool_call['reasoning']}")
                    if tool_call['execution_time']:
                        response_parts.append(f"   - **Time:** {tool_call['execution_time']:.2f}s")
                    if tool_call['error']:
                        response_parts.append(f"   - **Error:** {tool_call['error']}")
            
            # Add code executions
            if result.get('code_executed'):
                response_parts.append("\n## 💻 **Code Executed:**")
                for i, code_exec in enumerate(result['code_executed'], 1):
                    response_parts.append(f"### {i}. {code_exec['purpose']}")
                    response_parts.append(f"```python\n{code_exec['code']}\n```")
                    if code_exec['result'] and code_exec['result'].get('output'):
                        response_parts.append(f"**Output:**\n```\n{code_exec['result']['output']}\n```")
                    if code_exec['result'] and code_exec['result'].get('plots'):
                        for plot in code_exec['result']['plots']:
                            response_parts.append(f"**Plot Generated:** {plot['type']}")
            
            # Add Databricks notebook info
            if result.get('databricks_notebook'):
                notebook_info = result['databricks_notebook']
                response_parts.append("\n## 📓 **Databricks Notebook:**")
                if notebook_info.get('success'):
                    response_parts.append(f"✅ **Created:** {notebook_info.get('notebook_path', 'Unknown path')}")
                    if notebook_info.get('notebook_url'):
                        response_parts.append(f"🔗 **URL:** {notebook_info['notebook_url']}")
                else:
                    response_parts.append(f"❌ **Failed:** {notebook_info.get('error', 'Unknown error')}")
            
            # Add debug info if available
            if result.get('debug_info'):
                response_parts.append("\n## 🐛 **Debug Info:**")
                debug_info = result['debug_info']
                if debug_info.get('files_received'):
                    response_parts.append(f"**Files Received:** {debug_info['files_received']}")
                if debug_info.get('files_exist'):
                    response_parts.append("**File Existence Check:**")
                    for file_info in debug_info['files_exist']:
                        status = "✅" if file_info['exists'] else "❌"
                        response_parts.append(f"  {status} {file_info['path']} (exists: {file_info['exists']})")
                        response_parts.append(f"      Absolute path: {file_info['absolute_path']}")
            
            # Add final insights
            if result.get('final_insights'):
                response_parts.append(f"\n## 🎯 **Key Insights:**\n{result['final_insights']}")
            
            return "\n".join(response_parts)
            
        except Exception as e:
            return f"Error in enhanced analysis: {str(e)}"

# API Routes (same as before)
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "bedrock_available": BEDROCK_AVAILABLE,
        "version": "2.0.0"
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
        title="New EDA Session",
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
    
    # Process with enhanced EDA agent
    try:
        agent = EDAAgentWrapper(session.model_settings)
        
        # Convert file names to full paths
        file_paths = []
        if request.files:
            for filename in request.files:
                if filename in uploaded_files:
                    file_paths.append(uploaded_files[filename])
                    if filename not in session.files:
                        session.files.append(filename)
        
        response_content = agent.process_message(request.message, file_paths)
        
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
        error_message = f"Error processing message: {str(e)}"
        assistant_message = ChatMessage(
            role="assistant",
            content=f"I apologize, but I encountered an error: {error_message}",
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
