#!/usr/bin/env python3
"""
Enhanced EDA Agent with visible reasoning, tool calls, and Databricks integration
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
from datetime import datetime
import json
import os
from pathlib import Path

from python_repl_tool import PythonREPL
from databricks_connector import DatabricksConnector
from bedrock_simple import invoke_bedrock_model

class ToolCall:
    """Represents a tool call with reasoning"""
    
    def __init__(self, tool_name: str, purpose: str, reasoning: str):
        self.tool_name = tool_name
        self.purpose = purpose
        self.reasoning = reasoning
        self.timestamp = datetime.now()
        self.result = None
        self.error = None
        self.execution_time = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "tool_name": self.tool_name,
            "purpose": self.purpose,
            "reasoning": self.reasoning,
            "timestamp": self.timestamp.isoformat(),
            "result": str(self.result)[:500] + "..." if self.result and len(str(self.result)) > 500 else self.result,
            "error": self.error,
            "execution_time": self.execution_time,
            "success": self.error is None
        }

class EnhancedEDAAgent:
    """Enhanced EDA Agent with comprehensive analysis capabilities"""
    
    def __init__(self, model_config: Dict[str, Any]):
        self.model_config = model_config
        self.python_repl = PythonREPL()
        self.tool_calls = []
        self.analysis_context = {}
        self.reasoning_log = []
        
        # Initialize Databricks connector
        self.databricks = DatabricksConnector(
            workspace_url="https://nykaa-dwh.cloud.databricks.com/",
            token="dkeabc9ce49b0ab23746d2a45ebba5588fee"
        )
    
    def add_reasoning(self, step: str, reasoning: str):
        """Add reasoning step to the log"""
        self.reasoning_log.append({
            "step": step,
            "reasoning": reasoning,
            "timestamp": datetime.now().isoformat()
        })
    
    def execute_tool(self, tool_name: str, purpose: str, reasoning: str, **kwargs) -> ToolCall:
        """Execute a tool with proper logging and reasoning"""
        
        tool_call = ToolCall(tool_name, purpose, reasoning)
        self.tool_calls.append(tool_call)
        
        try:
            start_time = datetime.now()
            
            if tool_name == "load_data":
                result = self._load_data(**kwargs)
            elif tool_name == "python_repl":
                result = self._execute_python(**kwargs)
            elif tool_name == "analyze_structure":
                result = self._analyze_structure(**kwargs)
            elif tool_name == "generate_insights":
                result = self._generate_insights(**kwargs)
            elif tool_name == "create_databricks_notebook":
                result = self._create_databricks_notebook(**kwargs)
            elif tool_name == "test_databricks_connection":
                result = self._test_databricks_connection()
            else:
                raise ValueError(f"Unknown tool: {tool_name}")
            
            end_time = datetime.now()
            tool_call.execution_time = (end_time - start_time).total_seconds()
            tool_call.result = result
            
        except Exception as e:
            tool_call.error = str(e)
        
        return tool_call
    
    def _load_data(self, file_path: str) -> Dict[str, Any]:
        """Load data from file"""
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
        
        # Create valid Python variable name
        base_name = Path(file_path).stem
        # Replace invalid characters with underscores
        df_name = "df_" + "".join(c if c.isalnum() else "_" for c in base_name)
        
        # Store in REPL globals
        self.python_repl.globals_dict[df_name] = df
        
        # Store context
        self.analysis_context['dataframe_name'] = df_name
        self.analysis_context['file_path'] = file_path
        self.analysis_context['shape'] = df.shape
        
        return {
            "dataframe_name": df_name,
            "shape": df.shape,
            "columns": df.columns.tolist(),
            "dtypes": df.dtypes.to_dict(),
            "memory_usage": df.memory_usage(deep=True).sum()
        }
    
    def _execute_python(self, code: str, description: str = "") -> Dict[str, Any]:
        """Execute Python code in REPL"""
        return self.python_repl.execute_code(code, description)
    
    def _analyze_structure(self, df_name: str) -> Dict[str, Any]:
        """Analyze data structure"""
        if df_name not in self.python_repl.globals_dict:
            raise ValueError(f"DataFrame {df_name} not found")
        
        df = self.python_repl.globals_dict[df_name]
        
        analysis = {
            "shape": df.shape,
            "columns": df.columns.tolist(),
            "dtypes": df.dtypes.to_dict(),
            "missing_values": df.isnull().sum().to_dict(),
            "memory_usage": df.memory_usage(deep=True).sum(),
            "numeric_columns": df.select_dtypes(include=['number']).columns.tolist(),
            "categorical_columns": df.select_dtypes(include=['object', 'category']).columns.tolist(),
            "datetime_columns": df.select_dtypes(include=['datetime']).columns.tolist()
        }
        
        return analysis
    
    def _generate_insights(self, context: str, user_request: str) -> str:
        """Generate AI insights using Bedrock"""
        prompt = f"""You are an expert data analyst. Based on the analysis context and user request, provide detailed insights.

Analysis Context:
{context}

User Request: {user_request}

Please provide:
1. Key findings from the data
2. Statistical insights
3. Data quality observations
4. Recommendations for further analysis
5. Potential business implications

Be specific and actionable in your recommendations."""
        
        response = invoke_bedrock_model(
            model_name=self.model_config.get('model_name', 'anthropic.claude-3-haiku-20240307-v1:0'),
            prompt=prompt,
            temperature=self.model_config.get('temperature', 0.7),
            max_tokens=self.model_config.get('max_tokens', 2000)
        )
        
        return response or "Unable to generate insights at this time."
    
    def _create_databricks_notebook(self, notebook_name: str, code_content: str) -> Dict[str, Any]:
        """Create Databricks notebook"""
        return self.databricks.create_notebook(notebook_name, code_content)
    
    def _test_databricks_connection(self) -> Dict[str, Any]:
        """Test Databricks connection"""
        return self.databricks.test_connection()
    
    def process_request(self, user_request: str, files: List[str] = None) -> Dict[str, Any]:
        """Process user request with full reasoning and tool visibility"""
        
        response = {
            "user_request": user_request,
            "reasoning_steps": [],
            "tool_calls": [],
            "analysis_summary": "",
            "code_executed": [],
            "databricks_notebook": None,
            "final_insights": "",
            "timestamp": datetime.now().isoformat(),
            "debug_info": {
                "files_received": files,
                "files_exist": []
            }
        }
        
        try:
            # Step 1: Understand the request
            self.add_reasoning(
                "Request Analysis",
                f"User is asking: '{user_request}'. I need to determine what analysis is required."
            )
            
            # Debug: Check files
            if files:
                for file_path in files:
                    exists = os.path.exists(file_path)
                    response["debug_info"]["files_exist"].append({
                        "path": file_path,
                        "exists": exists,
                        "absolute_path": os.path.abspath(file_path)
                    })
            
            # Step 2: Load data if files provided
            if files:
                for file_path in files:
                    if os.path.exists(file_path):
                        self.add_reasoning(
                            "Data Loading",
                            f"Loading data from {file_path} to begin analysis. This will be the foundation for all subsequent analysis."
                        )
                        
                        tool_call = self.execute_tool(
                            "load_data",
                            f"Load data from {Path(file_path).name}",
                            f"Need to load the data file to access it for analysis. This creates a DataFrame in memory.",
                            file_path=file_path
                        )
                        
                        if tool_call.error:
                            response["tool_calls"].append(tool_call.to_dict())
                            response["final_insights"] = f"Error loading data: {tool_call.error}"
                            return response
            
            # Step 3: Analyze data structure
            if 'dataframe_name' in self.analysis_context:
                df_name = self.analysis_context['dataframe_name']
                
                self.add_reasoning(
                    "Structure Analysis",
                    f"Analyzing the structure of {df_name} to understand data types, missing values, and overall data quality."
                )
                
                tool_call = self.execute_tool(
                    "analyze_structure",
                    "Analyze data structure and quality",
                    "Understanding the data structure is crucial for determining appropriate analysis methods.",
                    df_name=df_name
                )
                
                response["tool_calls"].append(tool_call.to_dict())
            
            # Step 4: Execute comprehensive analysis
            if 'dataframe_name' in self.analysis_context:
                df_name = self.analysis_context['dataframe_name']
                
                # Basic info
                self.add_reasoning(
                    "Basic Analysis",
                    "Executing basic data exploration to understand the dataset characteristics."
                )
                
                basic_code = self.python_repl.generate_analysis_code(df_name, "basic_info")
                tool_call = self.execute_tool(
                    "python_repl",
                    "Execute basic data analysis",
                    "Getting fundamental information about the dataset including shape, data types, and summary statistics.",
                    code=basic_code,
                    description="Basic dataset information"
                )
                response["tool_calls"].append(tool_call.to_dict())
                response["code_executed"].append({
                    "purpose": "Basic Analysis",
                    "code": basic_code,
                    "result": tool_call.result
                })
                
                # Missing data analysis
                self.add_reasoning(
                    "Missing Data Analysis",
                    "Checking for missing data patterns which could affect analysis validity."
                )
                
                missing_code = self.python_repl.generate_analysis_code(df_name, "missing_data")
                tool_call = self.execute_tool(
                    "python_repl",
                    "Analyze missing data patterns",
                    "Missing data can significantly impact analysis results and needs to be identified and handled appropriately.",
                    code=missing_code,
                    description="Missing data analysis"
                )
                response["tool_calls"].append(tool_call.to_dict())
                response["code_executed"].append({
                    "purpose": "Missing Data Analysis",
                    "code": missing_code,
                    "result": tool_call.result
                })
                
                # Correlation analysis
                self.add_reasoning(
                    "Correlation Analysis",
                    "Examining relationships between numeric variables to identify potential patterns and dependencies."
                )
                
                corr_code = self.python_repl.generate_analysis_code(df_name, "correlation")
                tool_call = self.execute_tool(
                    "python_repl",
                    "Perform correlation analysis",
                    "Understanding variable relationships helps identify key drivers and potential multicollinearity issues.",
                    code=corr_code,
                    description="Correlation analysis"
                )
                response["tool_calls"].append(tool_call.to_dict())
                response["code_executed"].append({
                    "purpose": "Correlation Analysis",
                    "code": corr_code,
                    "result": tool_call.result
                })
                
                # Distribution analysis
                self.add_reasoning(
                    "Distribution Analysis",
                    "Examining data distributions to understand variable characteristics and identify potential outliers."
                )
                
                dist_code = self.python_repl.generate_analysis_code(df_name, "distribution")
                tool_call = self.execute_tool(
                    "python_repl",
                    "Analyze data distributions",
                    "Distribution analysis reveals data patterns, skewness, and potential data quality issues.",
                    code=dist_code,
                    description="Distribution analysis"
                )
                response["tool_calls"].append(tool_call.to_dict())
                response["code_executed"].append({
                    "purpose": "Distribution Analysis",
                    "code": dist_code,
                    "result": tool_call.result
                })
                
                # Outlier detection
                self.add_reasoning(
                    "Outlier Detection",
                    "Identifying outliers that could skew analysis results or represent important edge cases."
                )
                
                outlier_code = self.python_repl.generate_analysis_code(df_name, "outliers")
                tool_call = self.execute_tool(
                    "python_repl",
                    "Detect outliers",
                    "Outliers can significantly impact statistical analysis and model performance, so they need to be identified and evaluated.",
                    code=outlier_code,
                    description="Outlier detection"
                )
                response["tool_calls"].append(tool_call.to_dict())
                response["code_executed"].append({
                    "purpose": "Outlier Detection",
                    "code": outlier_code,
                    "result": tool_call.result
                })
            
            # Step 5: Generate comprehensive insights
            self.add_reasoning(
                "Insight Generation",
                "Synthesizing all analysis results to provide actionable insights and recommendations."
            )
            
            context = self._build_analysis_context()
            tool_call = self.execute_tool(
                "generate_insights",
                "Generate comprehensive insights",
                "Combining all analysis results to provide meaningful business insights and recommendations.",
                context=context,
                user_request=user_request
            )
            response["tool_calls"].append(tool_call.to_dict())
            response["final_insights"] = tool_call.result
            
            # Step 6: Create Databricks notebook
            self.add_reasoning(
                "Databricks Integration",
                "Creating a Databricks notebook with all analysis code for verification and further exploration."
            )
            
            notebook_code = self._generate_notebook_code()
            notebook_name = f"EDA_Analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            tool_call = self.execute_tool(
                "create_databricks_notebook",
                "Create Databricks notebook for verification",
                "Creating a notebook in Databricks allows for verification of results and further collaborative analysis.",
                notebook_name=notebook_name,
                code_content=notebook_code
            )
            response["tool_calls"].append(tool_call.to_dict())
            response["databricks_notebook"] = tool_call.result
            
            # Step 7: Build analysis summary
            response["analysis_summary"] = self._build_analysis_summary()
            response["reasoning_steps"] = self.reasoning_log
            
        except Exception as e:
            response["error"] = str(e)
            response["final_insights"] = f"Analysis encountered an error: {str(e)}"
        
        return response
    
    def _build_analysis_context(self) -> str:
        """Build context string from all analysis results"""
        context_parts = []
        
        # Add tool execution results
        for tool_call in self.tool_calls:
            if tool_call.result and not tool_call.error:
                context_parts.append(f"Tool: {tool_call.tool_name}")
                context_parts.append(f"Purpose: {tool_call.purpose}")
                context_parts.append(f"Result: {str(tool_call.result)[:500]}")
                context_parts.append("---")
        
        return "\n".join(context_parts)
    
    def _generate_notebook_code(self) -> str:
        """Generate complete notebook code from all executed code"""
        notebook_parts = []
        
        notebook_parts.append("# EDA Analysis - Complete Code")
        notebook_parts.append("# Generated by Enhanced EDA Agent")
        notebook_parts.append("")
        notebook_parts.append("import pandas as pd")
        notebook_parts.append("import numpy as np")
        notebook_parts.append("import matplotlib.pyplot as plt")
        notebook_parts.append("import seaborn as sns")
        notebook_parts.append("")
        
        # Add data loading code
        if 'file_path' in self.analysis_context:
            file_path = self.analysis_context['file_path']
            df_name = self.analysis_context['dataframe_name']
            
            notebook_parts.append("# Load data")
            if file_path.endswith('.csv'):
                notebook_parts.append(f"{df_name} = pd.read_csv('{file_path}')")
            elif file_path.endswith(('.xlsx', '.xls')):
                notebook_parts.append(f"{df_name} = pd.read_excel('{file_path}')")
            notebook_parts.append("")
        
        # Add all executed code
        for execution in self.python_repl.execution_history:
            if execution['success']:
                notebook_parts.append(f"# {execution.get('description', 'Analysis')}")
                notebook_parts.append(execution['code'])
                notebook_parts.append("")
        
        return "\n".join(notebook_parts)
    
    def _build_analysis_summary(self) -> str:
        """Build comprehensive analysis summary"""
        summary_parts = []
        
        summary_parts.append("# 📊 EDA Analysis Summary")
        summary_parts.append("")
        
        # Dataset info
        if 'shape' in self.analysis_context:
            shape = self.analysis_context['shape']
            summary_parts.append(f"**Dataset Shape:** {shape[0]} rows × {shape[1]} columns")
        
        # Tool execution summary
        successful_tools = [tc for tc in self.tool_calls if not tc.error]
        failed_tools = [tc for tc in self.tool_calls if tc.error]
        
        summary_parts.append(f"**Tools Executed:** {len(successful_tools)} successful, {len(failed_tools)} failed")
        
        # Code execution summary
        code_executions = len(self.python_repl.execution_history)
        successful_code = len([ex for ex in self.python_repl.execution_history if ex['success']])
        
        summary_parts.append(f"**Code Executions:** {successful_code}/{code_executions} successful")
        
        # Variables created
        user_vars = self.python_repl.list_variables()
        if user_vars:
            summary_parts.append(f"**Variables Created:** {', '.join(user_vars.keys())}")
        
        return "\n".join(summary_parts)
