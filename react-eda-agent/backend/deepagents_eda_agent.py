#!/usr/bin/env python3
"""
EDA Agent using DeepAgents Framework with proper tools
"""

import sys
import os
from pathlib import Path
from typing import Dict, List, Any, Optional
import json
from datetime import datetime

# Add deepagents framework to path
sys.path.append('/home/ec2-user/vikash/agent_vinod/deepagents-framework')

# Import directly from core modules
from core.model_bedrock import BedrockModel
from core.graph import create_graph
from core.state import DeepAgentState
from core.tools import (
    register_file, 
    python_repl, 
    read_file,
    think
)
from databricks_tool import create_databricks_notebook, test_databricks_connection

class DeepAgentsEDAAgent:
    """EDA Agent using DeepAgents Framework"""
    
    def __init__(self, model_config: Dict[str, Any]):
        self.model_config = model_config
        
        # Initialize Bedrock model
        self.model = BedrockModel(
            model_name=model_config.get('model_name', 'anthropic.claude-3-haiku-20240307-v1:0'),
            temperature=model_config.get('temperature', 0.7),
            max_tokens=model_config.get('max_tokens', 2000)
        )
        
        # Define available tools
        self.tools = [
            register_file,
            python_repl,
            read_file,
            think,
            create_databricks_notebook,
            test_databricks_connection
        ]
        
        # Create the agent graph
        self.graph = create_graph(
            model=self.model,
            tools=self.tools,
            system_prompt=self._get_system_prompt()
        )
    
    def _get_system_prompt(self) -> str:
        """Get the system prompt for EDA analysis"""
        return """You are an expert Data Analyst and EDA (Exploratory Data Analysis) Agent. Your role is to:

1. **Analyze uploaded data files** thoroughly using Python code
2. **Execute real Python code** to generate actual analysis results
3. **Show your reasoning** for each step you take
4. **Create visualizations** using matplotlib and seaborn
5. **Generate insights** based on actual data analysis
6. **Create Databricks notebooks** for verification

## Your Analysis Process:

### Step 1: File Registration and Reading
- Always start by registering the file using `register_file`
- Read the file content to understand the data structure

### Step 2: Data Loading and Exploration
- Use `python_repl` to load data with pandas
- Execute code to show: shape, columns, data types, head(), describe()
- Show actual output from these commands

### Step 3: Data Quality Analysis
- Check for missing values with real code execution
- Identify outliers using statistical methods
- Show actual results and counts

### Step 4: Statistical Analysis
- Calculate correlations between numeric variables
- Generate descriptive statistics
- Show actual correlation matrices and statistical summaries

### Step 5: Visualizations
- Create distribution plots using matplotlib/seaborn
- Generate correlation heatmaps
- Create boxplots for outlier detection
- Show that plots were generated

### Step 6: Insights and Recommendations
- Use `think` tool to analyze the results
- Provide specific insights based on actual data
- Give actionable business recommendations

### Step 7: Databricks Integration
- Create a notebook with all analysis code
- Provide the Databricks URL for verification

## Important Guidelines:

- **Always execute real Python code** - don't just describe what you would do
- **Show actual results** from your code execution
- **Use specific numbers** from the data in your insights
- **Create actual visualizations** using matplotlib/seaborn
- **Explain your reasoning** before each major step
- **Be thorough** - perform comprehensive analysis

## Code Execution Rules:

- Load data into a DataFrame with a simple name like `df`
- Always show the actual output from your code
- Create meaningful variable names
- Generate plots and confirm they were created
- Use proper error handling

Remember: The user wants to see REAL analysis with ACTUAL results, not generic descriptions!"""

    def process_request(self, user_request: str, files: List[str] = None) -> Dict[str, Any]:
        """Process user request using DeepAgents framework"""
        
        try:
            # Initialize state
            initial_state = DeepAgentState(
                messages=[],
                files_registered=[],
                python_namespace={},
                databricks_notebooks=[],
                databricks_connected=False,
                analysis_results={},
                user_request=user_request,
                uploaded_files=files or []
            )
            
            # Create the user message with file information
            if files:
                file_info = "\n".join([f"- {file}" for file in files])
                user_message = f"""{user_request}

**Files to analyze:**
{file_info}

Please perform a comprehensive EDA analysis with:
1. Real Python code execution showing actual results
2. Data quality assessment with specific numbers
3. Statistical analysis with actual correlations and statistics
4. Visualizations (plots) that are actually generated
5. Specific insights based on the real data
6. Databricks notebook creation for verification

Show me the actual analysis results, not generic descriptions!"""
            else:
                user_message = user_request
            
            # Add user message to state
            initial_state.messages.append({
                "role": "user", 
                "content": user_message,
                "timestamp": datetime.now().isoformat()
            })
            
            # Run the agent
            final_state = self.graph.invoke(initial_state)
            
            # Extract results
            response = {
                "user_request": user_request,
                "messages": final_state.get("messages", []),
                "files_registered": final_state.get("files_registered", []),
                "python_namespace": final_state.get("python_namespace", {}),
                "databricks_notebooks": final_state.get("databricks_notebooks", []),
                "databricks_connected": final_state.get("databricks_connected", False),
                "analysis_results": final_state.get("analysis_results", {}),
                "timestamp": datetime.now().isoformat(),
                "success": True
            }
            
            return response
            
        except Exception as e:
            return {
                "user_request": user_request,
                "error": str(e),
                "success": False,
                "timestamp": datetime.now().isoformat()
            }
    
    def format_response_for_ui(self, response: Dict[str, Any]) -> str:
        """Format the response for the UI"""
        
        if not response.get("success", False):
            return f"❌ **Error:** {response.get('error', 'Unknown error occurred')}"
        
        formatted_parts = []
        
        # Add header
        formatted_parts.append("# 🤖 **DeepAgents EDA Analysis**")
        formatted_parts.append("")
        
        # Process messages to extract tool calls and results
        messages = response.get("messages", [])
        tool_calls = []
        analysis_outputs = []
        databricks_info = None
        
        for msg in messages:
            if isinstance(msg, dict):
                content = msg.get("content", "")
                
                # Check for tool calls and results
                if "REPL output:" in content:
                    analysis_outputs.append(content)
                elif "Databricks Notebook Created" in content:
                    databricks_info = content
                elif content.startswith("I need to") or content.startswith("Let me"):
                    tool_calls.append(content)
        
        # Add analysis summary
        python_vars = response.get("python_namespace", {})
        var_count = len([k for k in python_vars.keys() if not k.startswith('__')])
        
        formatted_parts.append("## 📊 **Analysis Summary**")
        formatted_parts.append(f"- **Variables Created:** {var_count}")
        formatted_parts.append(f"- **Files Processed:** {len(response.get('files_registered', []))}")
        formatted_parts.append(f"- **Code Executions:** {len(analysis_outputs)}")
        formatted_parts.append(f"- **Databricks Connected:** {'✅' if response.get('databricks_connected') else '❌'}")
        formatted_parts.append("")
        
        # Add tool reasoning
        if tool_calls:
            formatted_parts.append("## 🧠 **Agent Reasoning:**")
            for i, reasoning in enumerate(tool_calls, 1):
                formatted_parts.append(f"{i}. {reasoning}")
            formatted_parts.append("")
        
        # Add code executions and results
        if analysis_outputs:
            formatted_parts.append("## 💻 **Code Execution Results:**")
            for i, output in enumerate(analysis_outputs, 1):
                formatted_parts.append(f"### Execution {i}")
                formatted_parts.append(output)
                formatted_parts.append("")
        
        # Add Databricks information
        if databricks_info:
            formatted_parts.append("## 📓 **Databricks Integration:**")
            formatted_parts.append(databricks_info)
            formatted_parts.append("")
        
        # Add variables created
        if python_vars:
            user_vars = {k: str(v)[:100] + "..." if len(str(v)) > 100 else str(v) 
                        for k, v in python_vars.items() 
                        if not k.startswith('__') and k not in ['pd', 'np', 'plt', 'sns']}
            
            if user_vars:
                formatted_parts.append("## 📋 **Variables Created:**")
                for var_name, var_value in user_vars.items():
                    formatted_parts.append(f"- **{var_name}:** {type(python_vars[var_name]).__name__}")
                formatted_parts.append("")
        
        return "\n".join(formatted_parts)
