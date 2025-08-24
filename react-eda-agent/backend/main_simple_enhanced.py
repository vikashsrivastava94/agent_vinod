#!/usr/bin/env python3
"""
Enhanced FastAPI Backend with Better EDA Capabilities
Uses bedrock integration with proper data analysis tools
"""

import sys
import os
sys.path.append('/home/ec2-user/vikash/agent_vinod')

from fastapi import FastAPI, HTTPException, UploadFile, File, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Dict, List, Any, Optional
import json
import uuid
from datetime import datetime
import pandas as pd
import os
import shutil
from pathlib import Path
import io
import base64

# Import bedrock integration
try:
    from bedrock_integration import invoke_model
    BEDROCK_AVAILABLE = True
except ImportError:
    print("Bedrock integration not available")
    BEDROCK_AVAILABLE = False

app = FastAPI(title="EDA Agent API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000", 
        "http://localhost:3001",
        "http://54.242.142.141:3000",
        "http://54.242.142.141:3001",
        "*"  # Allow all origins for development
    ],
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
uploaded_files: Dict[str, str] = {}  # filename -> file_path

# Create uploads directory
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

class EnhancedEDAAgent:
    """Enhanced EDA Agent with proper data analysis capabilities"""
    
    def __init__(self, model_config: ModelConfig):
        self.model_config = model_config
        self.conversation_history = []
        self.data_context = {}
        
    def analyze_file(self, file_path: str) -> str:
        """Analyze a data file and return insights"""
        try:
            # Determine file type and load data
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
                return f"Unsupported file type: {file_ext}"
            
            # Store data context
            self.data_context[file_path] = {
                'dataframe': df,
                'shape': df.shape,
                'columns': df.columns.tolist(),
                'dtypes': df.dtypes.to_dict(),
                'missing_values': df.isnull().sum().to_dict(),
                'numeric_columns': df.select_dtypes(include=['number']).columns.tolist(),
                'categorical_columns': df.select_dtypes(include=['object', 'category']).columns.tolist()
            }
            
            # Generate analysis summary
            analysis = self._generate_data_summary(df, file_path)
            return analysis
            
        except Exception as e:
            return f"Error analyzing file {file_path}: {str(e)}"
    
    def _generate_data_summary(self, df: pd.DataFrame, file_path: str) -> str:
        """Generate a comprehensive data summary"""
        
        summary_parts = []
        
        # Basic info
        summary_parts.append(f"📊 **Data Analysis Summary for {Path(file_path).name}**\n")
        summary_parts.append(f"**Dataset Shape:** {df.shape[0]} rows × {df.shape[1]} columns\n")
        
        # Column information
        summary_parts.append("**Column Information:**")
        for col in df.columns:
            dtype = str(df[col].dtype)
            missing = df[col].isnull().sum()
            missing_pct = (missing / len(df)) * 100
            summary_parts.append(f"- `{col}`: {dtype} ({missing} missing, {missing_pct:.1f}%)")
        
        # Numeric columns summary
        numeric_cols = df.select_dtypes(include=['number']).columns
        if len(numeric_cols) > 0:
            summary_parts.append(f"\n**Numeric Columns ({len(numeric_cols)}):**")
            desc = df[numeric_cols].describe()
            for col in numeric_cols:
                summary_parts.append(f"- `{col}`: mean={desc.loc['mean', col]:.2f}, std={desc.loc['std', col]:.2f}, range=[{desc.loc['min', col]:.2f}, {desc.loc['max', col]:.2f}]")
        
        # Categorical columns summary
        cat_cols = df.select_dtypes(include=['object', 'category']).columns
        if len(cat_cols) > 0:
            summary_parts.append(f"\n**Categorical Columns ({len(cat_cols)}):**")
            for col in cat_cols:
                unique_count = df[col].nunique()
                top_value = df[col].mode().iloc[0] if len(df[col].mode()) > 0 else "N/A"
                summary_parts.append(f"- `{col}`: {unique_count} unique values, most frequent: '{top_value}'")
        
        # Missing data analysis
        missing_data = df.isnull().sum()
        if missing_data.sum() > 0:
            summary_parts.append(f"\n**Missing Data Analysis:**")
            for col in missing_data[missing_data > 0].index:
                pct = (missing_data[col] / len(df)) * 100
                summary_parts.append(f"- `{col}`: {missing_data[col]} missing ({pct:.1f}%)")
        
        # Data quality insights
        summary_parts.append(f"\n**Data Quality Insights:**")
        
        # Check for duplicates
        duplicates = df.duplicated().sum()
        if duplicates > 0:
            summary_parts.append(f"- ⚠️ Found {duplicates} duplicate rows ({(duplicates/len(df)*100):.1f}%)")
        else:
            summary_parts.append(f"- ✅ No duplicate rows found")
        
        # Check for potential outliers in numeric columns
        if len(numeric_cols) > 0:
            outlier_info = []
            for col in numeric_cols:
                Q1 = df[col].quantile(0.25)
                Q3 = df[col].quantile(0.75)
                IQR = Q3 - Q1
                outliers = df[(df[col] < Q1 - 1.5*IQR) | (df[col] > Q3 + 1.5*IQR)][col].count()
                if outliers > 0:
                    outlier_info.append(f"`{col}`: {outliers} potential outliers")
            
            if outlier_info:
                summary_parts.append(f"- ⚠️ Potential outliers detected:")
                for info in outlier_info:
                    summary_parts.append(f"  - {info}")
            else:
                summary_parts.append(f"- ✅ No obvious outliers detected in numeric columns")
        
        return "\n".join(summary_parts)
    
    def generate_code_for_analysis(self, request: str, file_paths: List[str]) -> str:
        """Generate Python code for specific analysis requests"""
        
        code_parts = []
        code_parts.append("import pandas as pd")
        code_parts.append("import numpy as np")
        code_parts.append("import matplotlib.pyplot as plt")
        code_parts.append("import seaborn as sns")
        code_parts.append("from scipy import stats")
        code_parts.append("")
        
        # Load data
        for i, file_path in enumerate(file_paths):
            var_name = f"df{i+1}" if len(file_paths) > 1 else "df"
            file_ext = Path(file_path).suffix.lower()
            
            if file_ext == '.csv':
                code_parts.append(f"{var_name} = pd.read_csv('{file_path}')")
            elif file_ext in ['.xlsx', '.xls']:
                code_parts.append(f"{var_name} = pd.read_excel('{file_path}')")
            elif file_ext == '.json':
                code_parts.append(f"{var_name} = pd.read_json('{file_path}')")
            elif file_ext == '.parquet':
                code_parts.append(f"{var_name} = pd.read_parquet('{file_path}')")
        
        code_parts.append("")
        
        # Generate analysis code based on request
        request_lower = request.lower()
        
        if any(word in request_lower for word in ['correlation', 'corr', 'relationship']):
            code_parts.append("# Correlation Analysis")
            code_parts.append("numeric_cols = df.select_dtypes(include=['number']).columns")
            code_parts.append("correlation_matrix = df[numeric_cols].corr()")
            code_parts.append("plt.figure(figsize=(10, 8))")
            code_parts.append("sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', center=0)")
            code_parts.append("plt.title('Correlation Matrix')")
            code_parts.append("plt.show()")
        
        elif any(word in request_lower for word in ['distribution', 'histogram', 'dist']):
            code_parts.append("# Distribution Analysis")
            code_parts.append("numeric_cols = df.select_dtypes(include=['number']).columns")
            code_parts.append("fig, axes = plt.subplots(len(numeric_cols), 1, figsize=(10, 6*len(numeric_cols)))")
            code_parts.append("if len(numeric_cols) == 1:")
            code_parts.append("    axes = [axes]")
            code_parts.append("for i, col in enumerate(numeric_cols):")
            code_parts.append("    df[col].hist(bins=30, ax=axes[i])")
            code_parts.append("    axes[i].set_title(f'Distribution of {col}')")
            code_parts.append("    axes[i].set_xlabel(col)")
            code_parts.append("    axes[i].set_ylabel('Frequency')")
            code_parts.append("plt.tight_layout()")
            code_parts.append("plt.show()")
        
        elif any(word in request_lower for word in ['outlier', 'anomaly', 'outliers']):
            code_parts.append("# Outlier Detection")
            code_parts.append("numeric_cols = df.select_dtypes(include=['number']).columns")
            code_parts.append("fig, axes = plt.subplots(1, len(numeric_cols), figsize=(5*len(numeric_cols), 6))")
            code_parts.append("if len(numeric_cols) == 1:")
            code_parts.append("    axes = [axes]")
            code_parts.append("for i, col in enumerate(numeric_cols):")
            code_parts.append("    df.boxplot(column=col, ax=axes[i])")
            code_parts.append("    axes[i].set_title(f'Outliers in {col}')")
            code_parts.append("plt.tight_layout()")
            code_parts.append("plt.show()")
        
        elif any(word in request_lower for word in ['summary', 'describe', 'statistics']):
            code_parts.append("# Descriptive Statistics")
            code_parts.append("print('Dataset Shape:', df.shape)")
            code_parts.append("print('\\nColumn Info:')")
            code_parts.append("print(df.info())")
            code_parts.append("print('\\nDescriptive Statistics:')")
            code_parts.append("print(df.describe())")
            code_parts.append("print('\\nMissing Values:')")
            code_parts.append("print(df.isnull().sum())")
        
        else:
            # General exploration
            code_parts.append("# General Data Exploration")
            code_parts.append("print('Dataset Shape:', df.shape)")
            code_parts.append("print('\\nFirst 5 rows:')")
            code_parts.append("print(df.head())")
            code_parts.append("print('\\nColumn Info:')")
            code_parts.append("print(df.info())")
            code_parts.append("print('\\nDescriptive Statistics:')")
            code_parts.append("print(df.describe())")
        
        return "\n".join(code_parts)
    
    def process_message(self, message: str, files: List[str] = None) -> str:
        """Process a message and return response"""
        
        try:
            # If files are provided, analyze them first
            file_analysis = ""
            if files:
                for file_path in files:
                    if os.path.exists(file_path):
                        analysis = self.analyze_file(file_path)
                        file_analysis += f"\n{analysis}\n"
            
            # Generate code if requested
            code_response = ""
            if files and any(word in message.lower() for word in ['code', 'python', 'script', 'analyze', 'plot', 'visualize']):
                code = self.generate_code_for_analysis(message, files)
                code_response = f"\n**Generated Python Code:**\n```python\n{code}\n```\n"
            
            # Use Bedrock for intelligent response
            if BEDROCK_AVAILABLE:
                context = f"""
Data Analysis Context:
{file_analysis}

Generated Code:
{code_response}

User Request: {message}
"""
                
                prompt = f"""You are an expert data analyst. Based on the data analysis and user request, provide a comprehensive response.

{context}

Please provide:
1. A clear answer to the user's question
2. Insights from the data analysis
3. Recommendations for next steps
4. Explanation of any generated code

Response:"""
                
                response = invoke_model(
                    prompt=prompt,
                    model_name=self.model_config.model_name,
                    temperature=self.model_config.temperature,
                    max_tokens=self.model_config.max_tokens,
                    top_p=self.model_config.top_p
                )
                
                return f"{file_analysis}{code_response}\n{response}"
            
            else:
                # Fallback response
                return f"{file_analysis}{code_response}\nI've analyzed your data and generated the requested code. Please let me know if you need any specific analysis or have questions about the results!"
                
        except Exception as e:
            return f"Error processing your request: {str(e)}"

# API Routes

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "bedrock_available": BEDROCK_AVAILABLE
    }

@app.get("/models")
async def get_available_models():
    """Get list of available models"""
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
    """Create a new chat session"""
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
    """List all chat sessions"""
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
    """Get a specific session"""
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return sessions[session_id]

@app.delete("/sessions/{session_id}")
async def delete_session(session_id: str):
    """Delete a session"""
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    del sessions[session_id]
    return {"message": "Session deleted successfully"}

@app.post("/sessions/{session_id}/messages")
async def send_message(session_id: str, request: SendMessageRequest):
    """Send a message to a session"""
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
    
    # Process with EDA agent
    try:
        agent = EnhancedEDAAgent(session.model_settings)
        
        # Convert file names to full paths if provided
        file_paths = []
        if request.files:
            for filename in request.files:
                if filename in uploaded_files:
                    file_paths.append(uploaded_files[filename])
                    # Add to session files if not already there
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
        
        # Update session title if it's the first message
        if len(session.messages) == 2:  # user + assistant
            session.title = request.message[:50] + "..." if len(request.message) > 50 else request.message
        
        return SendMessageResponse(message=assistant_message)
        
    except Exception as e:
        error_message = f"Error processing message: {str(e)}"
        assistant_message = ChatMessage(
            role="assistant",
            content=f"I apologize, but I encountered an error while processing your request: {error_message}",
            timestamp=datetime.now().isoformat()
        )
        session.messages.append(assistant_message)
        
        return SendMessageResponse(message=assistant_message, error=error_message)

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """Upload a file for analysis"""
    try:
        # Generate unique filename
        file_id = str(uuid.uuid4())
        file_extension = Path(file.filename).suffix
        unique_filename = f"{file_id}{file_extension}"
        file_path = UPLOAD_DIR / unique_filename
        
        # Save file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Store file mapping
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
    """List uploaded files"""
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
