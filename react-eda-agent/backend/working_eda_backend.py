#!/usr/bin/env python3
"""
Working EDA Backend with Real Python Execution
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
import traceback
import base64

# Add the parent directory to path for imports
sys.path.append('/home/ec2-user/vikash/agent_vinod')

app = FastAPI(title="Working EDA API", version="1.0.0")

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

class RealPythonExecutor:
    """Real Python code executor that captures actual output"""
    
    def __init__(self):
        self.namespace = {
            'pd': pd,
            'np': np,
            'plt': plt,
            'sns': sns,
        }
        # Add built-ins
        import builtins
        self.namespace.update(vars(builtins))
    
    def execute_code(self, code: str) -> Dict[str, Any]:
        """Execute Python code and return real results"""
        
        # Clear any existing plots
        plt.close('all')
        
        # Capture stdout
        old_stdout = sys.stdout
        captured_output = io.StringIO()
        sys.stdout = captured_output
        
        result = {
            "success": False,
            "output": "",
            "error": "",
            "plots_created": 0
        }
        
        try:
            # Execute the code
            exec(code, self.namespace)
            
            # Get the output
            output = captured_output.getvalue()
            result["output"] = output if output.strip() else "Code executed successfully (no output)"
            result["success"] = True
            
            # Check for plots
            if plt.get_fignums():
                result["plots_created"] = len(plt.get_fignums())
                # Close plots to prevent memory issues
                plt.close('all')
            
        except Exception as e:
            result["error"] = f"{type(e).__name__}: {str(e)}"
            result["success"] = False
        
        finally:
            # Restore stdout
            sys.stdout = old_stdout
        
        return result

class WorkingEDAAgent:
    """Working EDA Agent that provides real analysis"""
    
    def __init__(self):
        self.executor = RealPythonExecutor()
    
    def analyze_data(self, file_paths: List[str], user_request: str) -> str:
        """Perform real data analysis"""
        
        response_parts = []
        response_parts.append("# 📊 **Real EDA Analysis Results**")
        response_parts.append("")
        
        if not file_paths:
            response_parts.append("❌ **No files provided for analysis**")
            return "\n".join(response_parts)
        
        # Load the first file
        file_path = file_paths[0]
        file_name = Path(file_path).name
        
        response_parts.append(f"## 📁 **Analyzing File: {file_name}**")
        response_parts.append("")
        
        # Step 1: Load data
        load_code = self._get_load_code(file_path)
        load_result = self.executor.execute_code(load_code)
        
        if not load_result["success"]:
            response_parts.append(f"❌ **Error loading data:** {load_result['error']}")
            return "\n".join(response_parts)
        
        response_parts.append("✅ **Data loaded successfully**")
        response_parts.append("")
        
        # Step 2: Basic information
        response_parts.append("## 📋 **Dataset Information**")
        
        info_code = """
print("Dataset Shape:", df.shape)
print("\\nColumn Names and Types:")
for col in df.columns:
    print(f"  {col}: {df[col].dtype}")

print("\\nFirst 5 rows:")
print(df.head().to_string())

print("\\nBasic Statistics:")
print(df.describe().to_string())
"""
        
        info_result = self.executor.execute_code(info_code)
        if info_result["success"]:
            response_parts.append("```")
            response_parts.append(info_result["output"])
            response_parts.append("```")
        response_parts.append("")
        
        # Step 3: Missing values
        response_parts.append("## 🔍 **Missing Values Analysis**")
        
        missing_code = """
missing_counts = df.isnull().sum()
missing_percentages = (missing_counts / len(df)) * 100

print("Missing Values Summary:")
has_missing = False
for col in df.columns:
    if missing_counts[col] > 0:
        print(f"  {col}: {missing_counts[col]} ({missing_percentages[col]:.2f}%)")
        has_missing = True

if not has_missing:
    print("  ✅ No missing values found!")
"""
        
        missing_result = self.executor.execute_code(missing_code)
        if missing_result["success"]:
            response_parts.append("```")
            response_parts.append(missing_result["output"])
            response_parts.append("```")
        response_parts.append("")
        
        # Step 4: Correlations
        response_parts.append("## 🔗 **Correlation Analysis**")
        
        corr_code = """
numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
print(f"Numeric columns found: {len(numeric_cols)}")
print(f"Columns: {numeric_cols}")

if len(numeric_cols) > 1:
    corr_matrix = df[numeric_cols].corr()
    print("\\nCorrelation Matrix:")
    print(corr_matrix.to_string())
    
    # Find strong correlations
    print("\\nStrong Correlations (|r| > 0.7):")
    strong_corr_found = False
    for i in range(len(corr_matrix.columns)):
        for j in range(i+1, len(corr_matrix.columns)):
            corr_val = corr_matrix.iloc[i, j]
            if abs(corr_val) > 0.7:
                col1, col2 = corr_matrix.columns[i], corr_matrix.columns[j]
                print(f"  {col1} ↔ {col2}: {corr_val:.3f}")
                strong_corr_found = True
    
    if not strong_corr_found:
        print("  No strong correlations found")
        
    # Create correlation heatmap
    plt.figure(figsize=(10, 8))
    sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', center=0, 
                square=True, fmt='.2f')
    plt.title('Correlation Matrix')
    plt.tight_layout()
    plt.show()
    print("\\n📊 Correlation heatmap created")
    
else:
    print("Not enough numeric columns for correlation analysis")
"""
        
        corr_result = self.executor.execute_code(corr_code)
        if corr_result["success"]:
            response_parts.append("```")
            response_parts.append(corr_result["output"])
            response_parts.append("```")
            if corr_result["plots_created"] > 0:
                response_parts.append("✅ **Correlation heatmap generated**")
        response_parts.append("")
        
        # Step 5: Outliers
        response_parts.append("## 🎯 **Outlier Detection**")
        
        outlier_code = """
numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()

if len(numeric_cols) > 0:
    print("Outlier Analysis (IQR Method):")
    total_outliers = 0
    
    for col in numeric_cols:
        Q1 = df[col].quantile(0.25)
        Q3 = df[col].quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        
        outliers = df[(df[col] < lower_bound) | (df[col] > upper_bound)]
        outlier_count = len(outliers)
        outlier_pct = (outlier_count / len(df)) * 100
        
        print(f"  {col}: {outlier_count} outliers ({outlier_pct:.2f}%)")
        total_outliers += outlier_count
    
    print(f"\\nTotal outliers across all columns: {total_outliers}")
    
    # Create boxplots
    if len(numeric_cols) <= 4:
        fig, axes = plt.subplots(1, len(numeric_cols), figsize=(4*len(numeric_cols), 6))
        if len(numeric_cols) == 1:
            axes = [axes]
        
        for i, col in enumerate(numeric_cols):
            df.boxplot(column=col, ax=axes[i])
            axes[i].set_title(f'Outliers in {col}')
        
        plt.tight_layout()
        plt.show()
        print("\\n📊 Boxplots created for outlier visualization")
    
else:
    print("No numeric columns found for outlier analysis")
"""
        
        outlier_result = self.executor.execute_code(outlier_code)
        if outlier_result["success"]:
            response_parts.append("```")
            response_parts.append(outlier_result["output"])
            response_parts.append("```")
            if outlier_result["plots_created"] > 0:
                response_parts.append("✅ **Boxplots generated**")
        response_parts.append("")
        
        # Step 6: Summary insights
        response_parts.append("## 💡 **Key Insights**")
        
        # Get actual data info for insights
        try:
            df = self.executor.namespace.get('df')
            if df is not None:
                insights = []
                insights.append(f"📊 **Dataset contains {df.shape[0]:,} rows and {df.shape[1]} columns**")
                
                numeric_cols = df.select_dtypes(include=[np.number]).columns
                categorical_cols = df.select_dtypes(include=['object', 'category']).columns
                
                insights.append(f"🔢 **{len(numeric_cols)} numeric columns, {len(categorical_cols)} categorical columns**")
                
                missing_total = df.isnull().sum().sum()
                if missing_total == 0:
                    insights.append("✅ **No missing values - clean dataset**")
                else:
                    insights.append(f"⚠️ **{missing_total} missing values found**")
                
                # Memory usage
                memory_mb = df.memory_usage(deep=True).sum() / 1024 / 1024
                insights.append(f"💾 **Memory usage: {memory_mb:.2f} MB**")
                
                response_parts.extend(insights)
            
        except Exception as e:
            response_parts.append(f"Error generating insights: {str(e)}")
        
        response_parts.append("")
        response_parts.append("## ✅ **Analysis Complete**")
        response_parts.append("Real data analysis performed with actual Python code execution!")
        
        return "\n".join(response_parts)
    
    def _get_load_code(self, file_path: str) -> str:
        """Get the appropriate code to load a file"""
        file_ext = Path(file_path).suffix.lower()
        
        if file_ext == '.csv':
            return f"df = pd.read_csv('{file_path}')"
        elif file_ext in ['.xlsx', '.xls']:
            return f"df = pd.read_excel('{file_path}')"
        elif file_ext == '.json':
            return f"df = pd.read_json('{file_path}')"
        elif file_ext == '.parquet':
            return f"df = pd.read_parquet('{file_path}')"
        else:
            return f"# Unsupported file type: {file_ext}"

# API Routes
@app.get("/debug/cors")
async def debug_cors():
    return {
        "message": "CORS test successful",
        "timestamp": datetime.now().isoformat(),
        "headers_received": "Check browser network tab"
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0",
        "message": "Working EDA Backend with Real Python Execution"
    }

@app.post("/sessions")
async def create_session(model_config: ModelConfig = None):
    print(f"DEBUG: Session creation request received")
    print(f"DEBUG: Model config received: {model_config}")
    
    if model_config is None:
        model_config = ModelConfig()
        print(f"DEBUG: Using default model config: {model_config}")
    
    session_id = str(uuid.uuid4())
    now = datetime.now().isoformat()
    
    session = ChatSession(
        session_id=session_id,
        title="New EDA Analysis",
        messages=[],
        created_at=now,
        updated_at=now,
        model_settings=model_config,
        files=[]
    )
    
    sessions[session_id] = session
    print(f"DEBUG: Session created successfully with ID: {session_id}")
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
    
    # Debug logging
    print(f"DEBUG: Received message request:")
    print(f"  - Session ID: {session_id}")
    print(f"  - Message: {request.message[:100]}...")
    print(f"  - Files in request: {request.files}")
    print(f"  - Available uploaded files: {list(uploaded_files.keys())}")
    print(f"  - Uploaded files dict: {uploaded_files}")
    
    try:
        # Create EDA agent
        agent = WorkingEDAAgent()
        
        # Convert file names to full paths
        file_paths = []
        if request.files:
            print(f"DEBUG: Processing {len(request.files)} files")
            for filename in request.files:
                print(f"DEBUG: Looking for file: {filename}")
                if filename in uploaded_files:
                    file_path = uploaded_files[filename]
                    file_paths.append(file_path)
                    print(f"DEBUG: Found file path: {file_path}")
                    if filename not in session.files:
                        session.files.append(filename)
                else:
                    print(f"DEBUG: File {filename} not found in uploaded_files")
        
        print(f"DEBUG: Final file_paths: {file_paths}")
        
        # Perform analysis
        if file_paths:
            print(f"DEBUG: Analyzing {len(file_paths)} files")
            response_content = agent.analyze_data(file_paths, request.message)
        else:
            print("DEBUG: No files found, returning default message")
            response_content = """# 📊 **EDA Agent Ready**

Please upload a data file (CSV, Excel, JSON, or Parquet) to begin analysis.

I will provide:
- ✅ **Real Python code execution**
- 📊 **Actual data statistics and insights**
- 🔍 **Missing values analysis**
- 🔗 **Correlation analysis with heatmaps**
- 🎯 **Outlier detection with visualizations**
- 💡 **Data-driven insights**

Upload your file and ask me to analyze it!"""
        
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
        error_message = f"Error in EDA analysis: {str(e)}\n\nTraceback:\n{traceback.format_exc()}"
        assistant_message = ChatMessage(
            role="assistant",
            content=f"❌ **Error:** {error_message}",
            timestamp=datetime.now().isoformat()
        )
        session.messages.append(assistant_message)
        
        return SendMessageResponse(message=assistant_message, error=str(e))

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
