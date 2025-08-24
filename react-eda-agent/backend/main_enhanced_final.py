#!/usr/bin/env python3
"""
Enhanced FastAPI Backend with Real Python Execution and Databricks Integration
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
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import io
import base64
import traceback
import subprocess
import tempfile

# Import bedrock integration
from bedrock_simple import invoke_bedrock_model
from databricks_connector import DatabricksConnector

app = FastAPI(title="Enhanced EDA API", version="4.0.0")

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

# Initialize Databricks connector
databricks = DatabricksConnector(
    workspace_url="https://nykaa-dwh.cloud.databricks.com/",
    token="dkeabc9ce49b0ab23746d2a45ebba5588fee"
)

class PythonExecutor:
    """Enhanced Python executor with proper output capture"""
    
    def __init__(self):
        self.namespace = {
            'pd': pd,
            'np': np,
            'plt': plt,
            'sns': sns,
            '__builtins__': __builtins__
        }
        self.execution_history = []
    
    def execute_code(self, code: str, description: str = "") -> Dict[str, Any]:
        """Execute Python code and capture all outputs including plots"""
        
        result = {
            "code": code,
            "description": description,
            "success": False,
            "output": "",
            "error": "",
            "plots": [],
            "variables_created": []
        }
        
        try:
            # Clear any existing plots
            plt.clf()
            plt.close('all')
            
            # Capture stdout
            old_stdout = sys.stdout
            sys.stdout = captured_output = io.StringIO()
            
            # Track variables before execution
            vars_before = set(self.namespace.keys())
            
            # Execute code
            exec(code, self.namespace)
            
            # Restore stdout
            sys.stdout = old_stdout
            
            # Get output
            output = captured_output.getvalue()
            result["output"] = output if output.strip() else "Code executed successfully."
            
            # Track new variables
            vars_after = set(self.namespace.keys())
            new_vars = vars_after - vars_before
            result["variables_created"] = list(new_vars)
            
            # Handle matplotlib plots
            if plt.get_fignums():
                for fig_num in plt.get_fignums():
                    fig = plt.figure(fig_num)
                    
                    # Save plot to base64
                    img_buffer = io.BytesIO()
                    fig.savefig(img_buffer, format='png', bbox_inches='tight', dpi=150)
                    img_buffer.seek(0)
                    img_base64 = base64.b64encode(img_buffer.getvalue()).decode()
                    
                    result["plots"].append({
                        "type": "matplotlib",
                        "data": f"data:image/png;base64,{img_base64}",
                        "figure_number": fig_num
                    })
                    
                    plt.close(fig)
            
            result["success"] = True
            
        except Exception as e:
            sys.stdout = old_stdout
            result["error"] = f"{type(e).__name__}: {str(e)}"
            result["success"] = False
        
        self.execution_history.append(result)
        return result
    
    def get_variable_info(self, var_name: str) -> Dict[str, Any]:
        """Get information about a variable"""
        if var_name not in self.namespace:
            return {"exists": False}
        
        var = self.namespace[var_name]
        info = {
            "exists": True,
            "type": type(var).__name__,
            "value": str(var)[:200] + "..." if len(str(var)) > 200 else str(var)
        }
        
        if isinstance(var, pd.DataFrame):
            info.update({
                "shape": var.shape,
                "columns": var.columns.tolist(),
                "dtypes": var.dtypes.to_dict()
            })
        
        return info

class EnhancedEDAAgent:
    """Enhanced EDA Agent with real Python execution"""
    
    def __init__(self, model_config: ModelConfig):
        self.model_config = model_config
        self.python_executor = PythonExecutor()
        self.analysis_steps = []
        self.databricks_notebooks = []
    
    def process_request(self, user_request: str, files: List[str] = None) -> str:
        """Process user request with comprehensive EDA analysis"""
        
        response_parts = []
        
        # Header
        response_parts.append("# 🤖 **Enhanced EDA Analysis**")
        response_parts.append("")
        
        try:
            # Step 1: Load and analyze files
            if files:
                for file_path in files:
                    if os.path.exists(file_path):
                        response_parts.append(f"## 📁 **Loading File: {Path(file_path).name}**")
                        
                        # Load data
                        load_result = self._load_and_analyze_file(file_path)
                        response_parts.extend(load_result)
            
            # Step 2: Perform comprehensive analysis
            if self.python_executor.namespace.get('df') is not None:
                response_parts.append("## 📊 **Comprehensive Data Analysis**")
                
                # Basic analysis
                basic_result = self._perform_basic_analysis()
                response_parts.extend(basic_result)
                
                # Statistical analysis
                stats_result = self._perform_statistical_analysis()
                response_parts.extend(stats_result)
                
                # Visualizations
                viz_result = self._create_visualizations()
                response_parts.extend(viz_result)
                
                # Generate insights
                insights_result = self._generate_ai_insights(user_request)
                response_parts.extend(insights_result)
                
                # Create Databricks notebook
                notebook_result = self._create_databricks_notebook()
                response_parts.extend(notebook_result)
            
            # Summary
            response_parts.append("## 📋 **Analysis Summary**")
            response_parts.append(f"- **Code Executions:** {len(self.python_executor.execution_history)}")
            response_parts.append(f"- **Variables Created:** {len([v for v in self.python_executor.namespace.keys() if not v.startswith('__') and v not in ['pd', 'np', 'plt', 'sns']])}")
            response_parts.append(f"- **Analysis Steps:** {len(self.analysis_steps)}")
            response_parts.append(f"- **Databricks Notebooks:** {len(self.databricks_notebooks)}")
            
        except Exception as e:
            response_parts.append(f"❌ **Error:** {str(e)}")
            response_parts.append(f"```\n{traceback.format_exc()}\n```")
        
        return "\n".join(response_parts)
    
    def _load_and_analyze_file(self, file_path: str) -> List[str]:
        """Load and perform initial analysis of a file"""
        results = []
        
        # Load data
        file_ext = Path(file_path).suffix.lower()
        
        if file_ext == '.csv':
            load_code = f"df = pd.read_csv('{file_path}')"
        elif file_ext in ['.xlsx', '.xls']:
            load_code = f"df = pd.read_excel('{file_path}')"
        elif file_ext == '.json':
            load_code = f"df = pd.read_json('{file_path}')"
        else:
            results.append(f"❌ Unsupported file type: {file_ext}")
            return results
        
        # Execute loading
        load_result = self.python_executor.execute_code(load_code, "Load data file")
        
        if load_result["success"]:
            results.append("✅ **Data loaded successfully**")
            
            # Basic info
            info_code = """
print("Dataset Shape:", df.shape)
print("\\nColumn Names:")
print(df.columns.tolist())
print("\\nData Types:")
print(df.dtypes)
print("\\nFirst 5 rows:")
print(df.head())
"""
            
            info_result = self.python_executor.execute_code(info_code, "Basic dataset information")
            
            if info_result["success"]:
                results.append("### 📋 **Dataset Information**")
                results.append(f"```\n{info_result['output']}\n```")
            
        else:
            results.append(f"❌ **Error loading data:** {load_result['error']}")
        
        return results
    
    def _perform_basic_analysis(self) -> List[str]:
        """Perform basic data analysis"""
        results = []
        
        # Missing values analysis
        missing_code = """
missing_data = df.isnull().sum()
missing_percent = (df.isnull().sum() / len(df)) * 100

print("Missing Values Analysis:")
for col in df.columns:
    if missing_data[col] > 0:
        print(f"{col}: {missing_data[col]} ({missing_percent[col]:.2f}%)")

if missing_data.sum() == 0:
    print("No missing values found!")
"""
        
        missing_result = self.python_executor.execute_code(missing_code, "Missing values analysis")
        
        if missing_result["success"]:
            results.append("### 🔍 **Missing Values Analysis**")
            results.append(f"```\n{missing_result['output']}\n```")
        
        # Descriptive statistics
        stats_code = """
print("Descriptive Statistics:")
print(df.describe())

print("\\nData Info:")
print(f"Total rows: {len(df)}")
print(f"Total columns: {len(df.columns)}")
print(f"Memory usage: {df.memory_usage(deep=True).sum() / 1024:.2f} KB")
"""
        
        stats_result = self.python_executor.execute_code(stats_code, "Descriptive statistics")
        
        if stats_result["success"]:
            results.append("### 📈 **Descriptive Statistics**")
            results.append(f"```\n{stats_result['output']}\n```")
        
        return results
    
    def _perform_statistical_analysis(self) -> List[str]:
        """Perform statistical analysis"""
        results = []
        
        # Correlation analysis
        corr_code = """
numeric_cols = df.select_dtypes(include=[np.number]).columns

if len(numeric_cols) > 1:
    correlation_matrix = df[numeric_cols].corr()
    print("Correlation Matrix:")
    print(correlation_matrix)
    
    # Find high correlations
    high_corr_pairs = []
    for i in range(len(correlation_matrix.columns)):
        for j in range(i+1, len(correlation_matrix.columns)):
            corr_val = correlation_matrix.iloc[i, j]
            if abs(corr_val) > 0.7:
                high_corr_pairs.append((correlation_matrix.columns[i], correlation_matrix.columns[j], corr_val))
    
    if high_corr_pairs:
        print("\\nHigh Correlations (|r| > 0.7):")
        for col1, col2, corr in high_corr_pairs:
            print(f"{col1} - {col2}: {corr:.3f}")
    else:
        print("\\nNo high correlations found (|r| > 0.7)")
else:
    print("Not enough numeric columns for correlation analysis")
"""
        
        corr_result = self.python_executor.execute_code(corr_code, "Correlation analysis")
        
        if corr_result["success"]:
            results.append("### 🔗 **Correlation Analysis**")
            results.append(f"```\n{corr_result['output']}\n```")
        
        # Outlier detection
        outlier_code = """
numeric_cols = df.select_dtypes(include=[np.number]).columns

print("Outlier Detection (IQR Method):")
for col in numeric_cols:
    Q1 = df[col].quantile(0.25)
    Q3 = df[col].quantile(0.75)
    IQR = Q3 - Q1
    lower_bound = Q1 - 1.5 * IQR
    upper_bound = Q3 + 1.5 * IQR
    
    outliers = df[(df[col] < lower_bound) | (df[col] > upper_bound)]
    print(f"{col}: {len(outliers)} outliers ({len(outliers)/len(df)*100:.2f}%)")
"""
        
        outlier_result = self.python_executor.execute_code(outlier_code, "Outlier detection")
        
        if outlier_result["success"]:
            results.append("### 🎯 **Outlier Detection**")
            results.append(f"```\n{outlier_result['output']}\n```")
        
        return results
    
    def _create_visualizations(self) -> List[str]:
        """Create data visualizations"""
        results = []
        
        # Correlation heatmap
        heatmap_code = """
numeric_cols = df.select_dtypes(include=[np.number]).columns

if len(numeric_cols) > 1:
    plt.figure(figsize=(10, 8))
    correlation_matrix = df[numeric_cols].corr()
    sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', center=0, 
                square=True, fmt='.2f', cbar_kws={'label': 'Correlation'})
    plt.title('Correlation Matrix Heatmap')
    plt.tight_layout()
    plt.show()
    print("Correlation heatmap created")
else:
    print("Not enough numeric columns for correlation heatmap")
"""
        
        heatmap_result = self.python_executor.execute_code(heatmap_code, "Correlation heatmap")
        
        if heatmap_result["success"]:
            results.append("### 🔥 **Correlation Heatmap**")
            results.append(f"```\n{heatmap_result['output']}\n```")
            
            if heatmap_result["plots"]:
                results.append("**Plot Generated:** ✅ Correlation heatmap")
        
        # Distribution plots
        dist_code = """
numeric_cols = df.select_dtypes(include=[np.number]).columns

if len(numeric_cols) > 0:
    n_cols = min(len(numeric_cols), 3)
    n_rows = (len(numeric_cols) + n_cols - 1) // n_cols
    
    fig, axes = plt.subplots(n_rows, n_cols, figsize=(15, 5*n_rows))
    if n_rows == 1 and n_cols == 1:
        axes = [axes]
    elif n_rows == 1:
        axes = axes
    else:
        axes = axes.flatten()
    
    for i, col in enumerate(numeric_cols):
        if i < len(axes):
            df[col].hist(bins=30, ax=axes[i], alpha=0.7, edgecolor='black')
            axes[i].set_title(f'Distribution of {col}')
            axes[i].set_xlabel(col)
            axes[i].set_ylabel('Frequency')
    
    # Hide empty subplots
    for i in range(len(numeric_cols), len(axes)):
        axes[i].set_visible(False)
    
    plt.tight_layout()
    plt.show()
    print(f"Distribution plots created for {len(numeric_cols)} numeric columns")
else:
    print("No numeric columns found for distribution plots")
"""
        
        dist_result = self.python_executor.execute_code(dist_code, "Distribution plots")
        
        if dist_result["success"]:
            results.append("### 📊 **Distribution Plots**")
            results.append(f"```\n{dist_result['output']}\n```")
            
            if dist_result["plots"]:
                results.append("**Plot Generated:** ✅ Distribution histograms")
        
        return results
    
    def _generate_ai_insights(self, user_request: str) -> List[str]:
        """Generate AI-powered insights"""
        results = []
        
        # Build context from analysis
        context_parts = []
        for execution in self.python_executor.execution_history:
            if execution["success"] and execution["output"]:
                context_parts.append(f"**{execution['description']}:**\n{execution['output']}")
        
        context = "\n\n".join(context_parts)
        
        prompt = f"""Based on the comprehensive data analysis performed, provide specific insights and recommendations.

**User Request:** {user_request}

**Analysis Results:**
{context}

Please provide:
1. **Key Findings:** Specific insights from the actual data analysis
2. **Statistical Insights:** Important patterns, correlations, and statistical observations
3. **Data Quality Assessment:** Comments on missing values, outliers, and data integrity
4. **Business Recommendations:** Actionable recommendations based on the findings
5. **Next Steps:** Suggestions for further analysis or data collection

Be specific and reference the actual numbers and findings from the analysis."""
        
        try:
            ai_response = invoke_bedrock_model(
                model_name=self.model_config.model_name,
                prompt=prompt,
                temperature=self.model_config.temperature,
                max_tokens=self.model_config.max_tokens
            )
            
            if ai_response:
                results.append("### 🧠 **AI-Generated Insights**")
                results.append(ai_response)
            else:
                results.append("### 🧠 **AI-Generated Insights**")
                results.append("Unable to generate AI insights at this time.")
                
        except Exception as e:
            results.append("### 🧠 **AI-Generated Insights**")
            results.append(f"Error generating insights: {str(e)}")
        
        return results
    
    def _create_databricks_notebook(self) -> List[str]:
        """Create Databricks notebook with all analysis code"""
        results = []
        
        try:
            # Collect all executed code
            notebook_code_parts = []
            notebook_code_parts.append("# Import libraries")
            notebook_code_parts.append("import pandas as pd")
            notebook_code_parts.append("import numpy as np")
            notebook_code_parts.append("import matplotlib.pyplot as plt")
            notebook_code_parts.append("import seaborn as sns")
            notebook_code_parts.append("")
            
            for execution in self.python_executor.execution_history:
                if execution["success"]:
                    notebook_code_parts.append(f"# {execution['description']}")
                    notebook_code_parts.append(execution['code'])
                    notebook_code_parts.append("")
            
            notebook_code = "\n".join(notebook_code_parts)
            
            # Create notebook
            notebook_name = f"EDA_Analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            notebook_result = databricks.create_notebook(notebook_name, notebook_code)
            
            if notebook_result.get("success"):
                results.append("### 📓 **Databricks Notebook Created**")
                results.append(f"✅ **Notebook:** {notebook_result['notebook_path']}")
                results.append(f"🔗 **URL:** {notebook_result['notebook_url']}")
                
                self.databricks_notebooks.append(notebook_result)
            else:
                results.append("### 📓 **Databricks Notebook**")
                results.append(f"❌ **Error:** {notebook_result.get('error', 'Unknown error')}")
                
        except Exception as e:
            results.append("### 📓 **Databricks Notebook**")
            results.append(f"❌ **Exception:** {str(e)}")
        
        return results

# API Routes
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "framework": "Enhanced EDA",
        "version": "4.0.0"
    }

@app.get("/models")
async def get_available_models():
    models = [
        "anthropic.claude-3-haiku-20240307-v1:0",
        "anthropic.claude-3-sonnet-20240229-v1:0",
        "anthropic.claude-3-opus-20240229-v1:0",
        "anthropic.claude-3-5-sonnet-20240620-v1:0",
        "us.anthropic.claude-3-5-haiku-20241022-v1:0"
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
        title="New Enhanced EDA Session",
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
    
    # Process with Enhanced EDA agent
    try:
        # Create agent instance
        agent = EnhancedEDAAgent(session.model_settings)
        
        # Convert file names to full paths
        file_paths = []
        if request.files:
            for filename in request.files:
                if filename in uploaded_files:
                    file_paths.append(uploaded_files[filename])
                    if filename not in session.files:
                        session.files.append(filename)
        
        # Process the request
        response_content = agent.process_request(request.message, file_paths)
        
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
            content=f"❌ **Enhanced EDA Error:** {error_message}",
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
