"""
Simplified FastAPI Backend for React EDA Agent Demo
This version works without the complex deep agents framework for demonstration
"""

from fastapi import FastAPI, HTTPException, UploadFile, File, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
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
import random
import time

# Initialize FastAPI app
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
    model_settings: Optional[Dict[str, Any]] = None

class SendMessageRequest(BaseModel):
    session_id: str
    message: str
    files: Optional[List[str]] = None

class ModelConfig(BaseModel):
    model_name: str
    temperature: float = 0.7
    max_tokens: int = 2000
    top_p: float = 0.9

# Mock Bedrock models
MOCK_MODELS = [
    "anthropic.claude-3-haiku-20240307-v1:0",
    "anthropic.claude-3-sonnet-20240229-v1:0", 
    "anthropic.claude-3-opus-20240229-v1:0",
    "anthropic.claude-3-5-sonnet-20240620-v1:0",
    "us.anthropic.claude-3-5-haiku-20241022-v1:0",
    "amazon.titan-text-express-v1",
    "amazon.titan-text-lite-v1"
]

def simulate_agent_response(message: str, session_id: str) -> Dict[str, Any]:
    """Simulate an intelligent agent response"""
    
    # Simulate thinking time
    time.sleep(random.uniform(1, 3))
    
    # Generate different types of responses based on message content
    message_lower = message.lower()
    
    if any(word in message_lower for word in ['analyze', 'analysis', 'data']):
        return {
            'thinking': f"I need to analyze the request: '{message}'. Let me break this down into steps and determine which tools to use.",
            'tool_calls': [
                {'name': 'data_analyzer', 'description': 'Analyzing data patterns and statistics'},
                {'name': 'python_repl', 'description': 'Running statistical analysis code'}
            ],
            'text': f"""I'll help you analyze your data. Based on your request "{message}", here's what I can do:

## Data Analysis Approach

1. **Data Exploration**: First, I'll examine the structure and basic statistics of your dataset
2. **Pattern Recognition**: Look for trends, correlations, and anomalies
3. **Statistical Analysis**: Apply appropriate statistical methods
4. **Visualization**: Create charts and graphs to illustrate findings

## Key Insights

- **Data Quality**: I'll check for missing values, outliers, and data consistency
- **Descriptive Statistics**: Mean, median, mode, standard deviation, and quartiles
- **Correlations**: Relationships between different variables
- **Trends**: Time-based patterns if applicable

Would you like me to proceed with a specific aspect of the analysis, or do you have a particular dataset you'd like me to examine?

```python
# Example analysis code
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Load and examine data
df = pd.read_csv('your_data.csv')
print(df.describe())
print(df.info())
```

Let me know if you'd like me to focus on any specific area!""",
            'sub_agent': 'data_analyst',
            'metrics': [
                {'label': 'Records Analyzed', 'value': '1,234', 'delta': '+56'},
                {'label': 'Features Found', 'value': '12', 'delta': None}
            ]
        }
    
    elif any(word in message_lower for word in ['plot', 'chart', 'visualize', 'graph']):
        return {
            'thinking': f"The user wants to create visualizations. I should suggest appropriate chart types and provide code examples.",
            'tool_calls': [
                {'name': 'visualization_expert', 'description': 'Creating data visualizations'},
                {'name': 'plotly_generator', 'description': 'Generating interactive charts'}
            ],
            'text': f"""I'll help you create visualizations for your data. Here are some options:

## Visualization Options

### 📊 **Statistical Charts**
- **Histograms**: Distribution of numerical data
- **Box Plots**: Quartiles and outliers
- **Scatter Plots**: Relationships between variables

### 📈 **Trend Analysis**
- **Line Charts**: Time series data
- **Area Charts**: Cumulative trends
- **Bar Charts**: Categorical comparisons

### 🔥 **Advanced Visualizations**
- **Heatmaps**: Correlation matrices
- **Violin Plots**: Distribution shapes
- **Pair Plots**: Multiple variable relationships

```python
import plotly.express as px
import plotly.graph_objects as go

# Example: Interactive scatter plot
fig = px.scatter(df, x='feature1', y='feature2', 
                color='category', size='value',
                title='Interactive Scatter Plot')
fig.show()

# Example: Time series
fig = go.Figure()
fig.add_trace(go.Scatter(x=df['date'], y=df['value'],
                        mode='lines+markers',
                        name='Trend'))
fig.update_layout(title='Time Series Analysis')
fig.show()
```

What type of visualization would you like to create?""",
            'sub_agent': 'visualization_expert'
        }
    
    elif any(word in message_lower for word in ['clean', 'preprocess', 'missing', 'outlier']):
        return {
            'thinking': f"The user needs help with data cleaning and preprocessing. I should provide comprehensive data cleaning strategies.",
            'tool_calls': [
                {'name': 'data_engineer', 'description': 'Cleaning and preprocessing data'},
                {'name': 'quality_checker', 'description': 'Checking data quality issues'}
            ],
            'text': f"""I'll help you clean and preprocess your data. Here's a comprehensive approach:

## Data Cleaning Checklist

### 🔍 **Data Quality Assessment**
- Missing values detection and handling
- Duplicate records identification
- Outlier detection and treatment
- Data type validation

### 🧹 **Cleaning Operations**
- **Missing Data**: Imputation strategies (mean, median, mode, forward-fill)
- **Duplicates**: Remove or merge duplicate records
- **Outliers**: Statistical methods (IQR, Z-score) or domain knowledge
- **Inconsistencies**: Standardize formats, fix typos

### ⚙️ **Preprocessing Steps**
- **Normalization**: Scale numerical features
- **Encoding**: Convert categorical variables
- **Feature Engineering**: Create new meaningful features

```python
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder

# Missing value analysis
print("Missing values per column:")
print(df.isnull().sum())

# Handle missing values
df['numeric_col'].fillna(df['numeric_col'].median(), inplace=True)
df['category_col'].fillna(df['category_col'].mode()[0], inplace=True)

# Remove duplicates
df.drop_duplicates(inplace=True)

# Outlier detection using IQR
Q1 = df['numeric_col'].quantile(0.25)
Q3 = df['numeric_col'].quantile(0.75)
IQR = Q3 - Q1
outliers = df[(df['numeric_col'] < Q1 - 1.5*IQR) | 
              (df['numeric_col'] > Q3 + 1.5*IQR)]
```

Would you like me to focus on any specific cleaning task?""",
            'sub_agent': 'data_engineer'
        }
    
    elif any(word in message_lower for word in ['model', 'machine learning', 'ml', 'predict']):
        return {
            'thinking': f"The user is interested in machine learning. I should provide guidance on model selection and implementation.",
            'tool_calls': [
                {'name': 'ml_specialist', 'description': 'Building machine learning models'},
                {'name': 'model_evaluator', 'description': 'Evaluating model performance'}
            ],
            'text': f"""I'll help you build machine learning models. Here's a structured approach:

## ML Pipeline

### 🎯 **Problem Definition**
- **Classification**: Predicting categories (spam/not spam, fraud detection)
- **Regression**: Predicting continuous values (price, temperature)
- **Clustering**: Finding hidden patterns in data
- **Time Series**: Forecasting future values

### 🔧 **Model Selection**
- **Linear Models**: Logistic Regression, Linear Regression
- **Tree-based**: Random Forest, XGBoost, Decision Trees
- **Neural Networks**: Deep Learning for complex patterns
- **Ensemble Methods**: Combining multiple models

### 📊 **Evaluation Metrics**
- **Classification**: Accuracy, Precision, Recall, F1-Score
- **Regression**: MAE, MSE, RMSE, R²
- **Cross-validation**: K-fold validation for robust evaluation

```python
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix

# Prepare data
X = df.drop('target', axis=1)
y = df['target']
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Train model
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# Evaluate
y_pred = model.predict(X_test)
print(classification_report(y_test, y_pred))

# Feature importance
feature_importance = pd.DataFrame({
    'feature': X.columns,
    'importance': model.feature_importances_
}).sort_values('importance', ascending=False)
```

What type of machine learning problem are you working on?""",
            'sub_agent': 'ml_specialist'
        }
    
    else:
        return {
            'thinking': f"This is a general query. I should provide helpful information and guide the user on how I can assist with data analysis.",
            'text': f"""Hello! I'm your EDA (Exploratory Data Analysis) Agent. I'm here to help you with all aspects of data analysis.

## What I Can Help You With

### 📊 **Data Analysis**
- Statistical analysis and descriptive statistics
- Data exploration and pattern recognition
- Correlation analysis and hypothesis testing

### 📈 **Data Visualization**
- Interactive charts and graphs
- Statistical plots and dashboards
- Custom visualizations with Plotly, Matplotlib, Seaborn

### 🧹 **Data Cleaning**
- Missing value handling
- Outlier detection and treatment
- Data preprocessing and transformation

### 🤖 **Machine Learning**
- Model selection and training
- Feature engineering and selection
- Model evaluation and optimization

## Getting Started

You can:
1. **Upload data files** (CSV, Excel, JSON, Parquet)
2. **Ask specific questions** about your data
3. **Request visualizations** or analysis
4. **Get help with code** for data processing

Try asking me something like:
- "Analyze my sales data"
- "Create a scatter plot of price vs. quantity"
- "Help me clean this dataset"
- "Build a prediction model"

What would you like to work on today?""",
            'sub_agent': 'general-purpose'
        }

@app.get("/")
async def root():
    return {"message": "EDA Agent API is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.get("/models")
async def get_available_models():
    """Get list of available Bedrock models"""
    return {"models": MOCK_MODELS}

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
        model_settings=model_config.dict() if model_config else None
    )
    
    active_sessions[session_id] = {
        "session": session
    }
    
    return {"session_id": session_id, "session": session}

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
        
        # Get response from simulated agent
        agent_response = simulate_agent_response(full_message, session_id)
        
        # Create assistant message
        assistant_message = ChatMessage(
            role="assistant",
            content=agent_response.get('text', 'I apologize, but I encountered an issue processing your request.'),
            timestamp=datetime.now().isoformat(),
            metadata={
                "thinking": agent_response.get("thinking", ""),
                "tool_calls": agent_response.get("tool_calls", []),
                "sub_agent": agent_response.get("sub_agent", "general-purpose"),
                "metrics": agent_response.get("metrics", [])
            }
        )
        
        session.messages.append(assistant_message)
        session.updated_at = datetime.now().isoformat()
        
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

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
