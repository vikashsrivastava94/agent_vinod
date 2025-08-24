#!/usr/bin/env python3
"""
Enhanced Business Analysis Agent with Tool Tracing
Provides comprehensive business insights with real-time tool execution tracking.
"""

import json
import time
from datetime import datetime
from typing import Dict, List, Any, Optional, Callable
from bedrock_integration import invoke_model
from databricks_integration import DatabricksClient, execution_tracker

class ToolTrace:
    """Represents a single tool execution trace."""
    
    def __init__(self, tool_name: str, purpose: str, parameters: Dict[str, Any] = None):
        self.tool_name = tool_name
        self.purpose = purpose
        self.parameters = parameters or {}
        self.start_time = datetime.now()
        self.end_time = None
        self.status = "running"
        self.result = None
        self.error = None
        self.execution_time = None
    
    def complete(self, result: Any = None, error: str = None):
        """Mark the tool execution as complete."""
        self.end_time = datetime.now()
        self.execution_time = (self.end_time - self.start_time).total_seconds()
        
        if error:
            self.status = "error"
            self.error = error
        else:
            self.status = "success"
            self.result = result
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            'tool_name': self.tool_name,
            'purpose': self.purpose,
            'parameters': self.parameters,
            'start_time': self.start_time.isoformat(),
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'status': self.status,
            'execution_time': self.execution_time,
            'error': self.error,
            'result_summary': str(self.result)[:200] + "..." if self.result and len(str(self.result)) > 200 else str(self.result)
        }

class ToolTracker:
    """Tracks tool executions for the analysis session."""
    
    def __init__(self):
        self.traces: List[ToolTrace] = []
        self.current_trace: Optional[ToolTrace] = None
        self.callbacks: List[Callable] = []
    
    def add_callback(self, callback: Callable):
        """Add a callback to be notified of tool executions."""
        self.callbacks.append(callback)
    
    def start_tool(self, tool_name: str, purpose: str, parameters: Dict[str, Any] = None) -> ToolTrace:
        """Start tracking a tool execution."""
        trace = ToolTrace(tool_name, purpose, parameters)
        self.traces.append(trace)
        self.current_trace = trace
        
        # Notify callbacks
        for callback in self.callbacks:
            try:
                callback("tool_started", trace)
            except Exception:
                pass  # Don't let callback errors break the flow
        
        return trace
    
    def complete_current_tool(self, result: Any = None, error: str = None):
        """Complete the current tool execution."""
        if self.current_trace:
            self.current_trace.complete(result, error)
            
            # Notify callbacks
            for callback in self.callbacks:
                try:
                    callback("tool_completed", self.current_trace)
                except Exception:
                    pass
            
            self.current_trace = None
    
    def get_execution_summary(self) -> Dict[str, Any]:
        """Get summary of all tool executions."""
        if not self.traces:
            return {'total_tools': 0}
        
        successful = sum(1 for trace in self.traces if trace.status == "success")
        failed = sum(1 for trace in self.traces if trace.status == "error")
        total_time = sum(trace.execution_time or 0 for trace in self.traces)
        
        return {
            'total_tools': len(self.traces),
            'successful': successful,
            'failed': failed,
            'success_rate': successful / len(self.traces) * 100 if self.traces else 0,
            'total_execution_time': total_time,
            'tools_used': list(set(trace.tool_name for trace in self.traces))
        }
    
    def get_traces(self) -> List[Dict[str, Any]]:
        """Get all traces as dictionaries."""
        return [trace.to_dict() for trace in self.traces]

class EnhancedBusinessAnalysisAgent:
    """Enhanced agent for generating comprehensive business analysis with tool tracing."""
    
    def __init__(self, model_name: str = "Claude 3.5 Sonnet", databricks_client: DatabricksClient = None):
        self.model_name = model_name
        self.databricks_client = databricks_client
        self.tool_tracker = ToolTracker()
        self.analysis_templates = {
            'ecommerce': self._get_ecommerce_template(),
            'sales': self._get_sales_template(),
            'customer': self._get_customer_template(),
            'financial': self._get_financial_template(),
            'marketing': self._get_marketing_template(),
            'general': self._get_general_template()
        }
        
        # Code execution history for intermediate vs final separation
        self.intermediate_code_history = []
        self.final_code_blocks = []
    
    def add_tool_callback(self, callback: Callable):
        """Add a callback for tool execution events."""
        self.tool_tracker.add_callback(callback)
    
    def execute_code_with_trace(self, code: str, purpose: str, cluster_id: str = None, 
                               is_final: bool = False) -> Dict[str, Any]:
        """Execute code with tool tracing."""
        
        # Start tool trace
        trace = self.tool_tracker.start_tool(
            "execute_code", 
            purpose, 
            {"code_length": len(code), "is_final": is_final}
        )
        
        try:
            if self.databricks_client and cluster_id:
                # Execute on Databricks
                result = self.databricks_client.execute_code(cluster_id, code)
                
                # Log execution
                execution_tracker.log_execution(code, result, {"purpose": purpose, "is_final": is_final})
                
                if is_final:
                    self.final_code_blocks.append({
                        'code': code,
                        'purpose': purpose,
                        'result': result,
                        'timestamp': datetime.now()
                    })
                else:
                    self.intermediate_code_history.append({
                        'code': code,
                        'purpose': purpose,
                        'result': result,
                        'timestamp': datetime.now()
                    })
                
                self.tool_tracker.complete_current_tool(result)
                return result
            else:
                # Simulate local execution for demonstration
                result = {
                    'status': 'success',
                    'results': {'data': f'Simulated execution of: {purpose}'},
                    'execution_time': 1.5
                }
                
                if is_final:
                    self.final_code_blocks.append({
                        'code': code,
                        'purpose': purpose,
                        'result': result,
                        'timestamp': datetime.now()
                    })
                else:
                    self.intermediate_code_history.append({
                        'code': code,
                        'purpose': purpose,
                        'result': result,
                        'timestamp': datetime.now()
                    })
                
                self.tool_tracker.complete_current_tool(result)
                return result
                
        except Exception as e:
            error_msg = f"Code execution failed: {str(e)}"
            self.tool_tracker.complete_current_tool(error=error_msg)
            return {
                'status': 'error',
                'message': error_msg,
                'execution_time': 0
            }
    
    def detect_business_domain(self, files_metadata: Dict[str, Any]) -> str:
        """Detect the business domain based on file metadata with tool tracing."""
        
        trace = self.tool_tracker.start_tool(
            "detect_business_domain", 
            "Analyze file metadata to determine business domain"
        )
        
        try:
            all_columns = []
            for filename, metadata in files_metadata.items():
                if 'columns' in metadata:
                    all_columns.extend([col.lower() for col in metadata['columns']])
            
            column_text = ' '.join(all_columns)
            
            # Domain detection based on column names
            if any(word in column_text for word in ['order', 'product', 'cart', 'purchase', 'sku']):
                domain = 'ecommerce'
            elif any(word in column_text for word in ['sales', 'revenue', 'deal', 'quota', 'pipeline']):
                domain = 'sales'
            elif any(word in column_text for word in ['customer', 'user', 'client', 'segment']):
                domain = 'customer'
            elif any(word in column_text for word in ['amount', 'cost', 'profit', 'expense', 'budget']):
                domain = 'financial'
            elif any(word in column_text for word in ['campaign', 'ad', 'click', 'impression', 'conversion']):
                domain = 'marketing'
            else:
                domain = 'general'
            
            self.tool_tracker.complete_current_tool(domain)
            return domain
            
        except Exception as e:
            self.tool_tracker.complete_current_tool(error=str(e))
            return 'general'
    
    def generate_comprehensive_analysis(self, files_metadata: Dict[str, Any], 
                                      business_context: str = "", 
                                      cluster_id: str = None) -> Dict[str, Any]:
        """Generate comprehensive business analysis plan with tool tracing."""
        
        trace = self.tool_tracker.start_tool(
            "generate_analysis_plan", 
            "Generate comprehensive business analysis strategy using AI model"
        )
        
        try:
            domain = self.detect_business_domain(files_metadata)
            template = self.analysis_templates[domain]
            
            # Create detailed file context
            files_context = self._create_detailed_context(files_metadata)
            
            system_prompt = f"""You are a senior business analyst and data scientist specializing in {domain} analytics. 
Generate a comprehensive business analysis plan that provides deep insights and actionable recommendations.

Business Context: {business_context}

Available Data:
{files_context}

Focus on:
1. Business KPIs and metrics that matter
2. Actionable insights for decision makers
3. Revenue impact and growth opportunities
4. Risk identification and mitigation
5. Strategic recommendations
6. Competitive advantages

Generate analysis that executives and business stakeholders can use to make informed decisions."""

            prompt = f"""Create a comprehensive business analysis plan for this {domain} data.

The analysis should include:

1. **Executive Summary** - Key findings and recommendations
2. **Business Metrics Analysis** - KPIs, trends, and performance indicators
3. **Customer/Market Insights** - Behavior patterns, segments, opportunities
4. **Revenue Analysis** - Growth drivers, optimization opportunities
5. **Risk Assessment** - Potential issues and mitigation strategies
6. **Strategic Recommendations** - Actionable next steps
7. **Competitive Intelligence** - Market positioning insights
8. **Forecasting & Predictions** - Future trends and projections

For each section, provide:
- Specific PySpark code to generate the analysis
- Business interpretation of results
- Actionable recommendations
- Visualization requirements

Return a structured analysis plan with executable code sections."""

            analysis_plan = invoke_model(
                model_name=self.model_name,
                prompt=prompt,
                temperature=0.1,
                max_tokens=4000,
                system_prompt=system_prompt
            )
            
            result = {
                'domain': domain,
                'analysis_plan': analysis_plan,
                'files_context': files_context,
                'timestamp': datetime.now()
            }
            
            self.tool_tracker.complete_current_tool(result)
            
            # Execute some intermediate exploratory code if cluster is available
            if cluster_id and self.databricks_client:
                self._execute_exploratory_analysis(files_metadata, cluster_id)
            
            return result
            
        except Exception as e:
            error_msg = f"Failed to generate analysis plan: {str(e)}"
            self.tool_tracker.complete_current_tool(error=error_msg)
            return {
                'error': error_msg,
                'domain': 'general',
                'timestamp': datetime.now()
            }
    
    def _execute_exploratory_analysis(self, files_metadata: Dict[str, Any], cluster_id: str):
        """Execute intermediate exploratory analysis."""
        
        for filename, metadata in files_metadata.items():
            if metadata['file_type'] == 'csv':
                var_name = filename.replace('.csv', '').replace('-', '_').replace(' ', '_')
                
                # Basic data exploration (intermediate)
                exploration_code = f"""
# Basic exploration of {filename}
{var_name}_df = spark.read.csv("{metadata['dbfs_path']}", header=True, inferSchema=True)
print(f"Dataset shape: {{{var_name}_df.count()}} rows")
print("Schema:")
{var_name}_df.printSchema()
print("Sample data:")
{var_name}_df.show(5)
"""
                
                self.execute_code_with_trace(
                    exploration_code, 
                    f"Explore dataset structure for {filename}", 
                    cluster_id, 
                    is_final=False
                )
    
    def create_consolidated_notebook(self, analysis_plan: Dict[str, Any], 
                                   files_metadata: Dict[str, Any],
                                   notebook_name: str) -> str:
        """Create a consolidated Databricks notebook with only final, polished code."""
        
        trace = self.tool_tracker.start_tool(
            "create_notebook", 
            "Generate consolidated Databricks notebook with final analysis code"
        )
        
        try:
            notebook_content = self._generate_notebook_header(notebook_name, analysis_plan)
            
            # Add data loading section (final code)
            notebook_content += self._generate_data_loading_section(files_metadata)
            
            # Add analysis sections (final code only)
            if 'analysis_plan' in analysis_plan:
                notebook_content += self._parse_and_format_final_analysis(analysis_plan['analysis_plan'])
            
            # Add any final code blocks that were generated during analysis
            if self.final_code_blocks:
                notebook_content += self._add_final_code_blocks()
            
            # Add footer
            notebook_content += self._generate_notebook_footer()
            
            self.tool_tracker.complete_current_tool({"notebook_length": len(notebook_content)})
            return notebook_content
            
        except Exception as e:
            self.tool_tracker.complete_current_tool(error=str(e))
            return f"# Error generating notebook: {str(e)}"
    
    def get_tool_execution_summary(self) -> Dict[str, Any]:
        """Get summary of all tool executions."""
        return self.tool_tracker.get_execution_summary()
    
    def get_tool_traces(self) -> List[Dict[str, Any]]:
        """Get all tool execution traces."""
        return self.tool_tracker.get_traces()
    
    def get_intermediate_code_history(self) -> List[Dict[str, Any]]:
        """Get history of intermediate code executions."""
        return self.intermediate_code_history
    
    def get_final_code_blocks(self) -> List[Dict[str, Any]]:
        """Get final code blocks for the notebook."""
        return self.final_code_blocks
    
    # ... (rest of the helper methods remain the same as in the original agent)
    
    def _create_detailed_context(self, files_metadata: Dict[str, Any]) -> str:
        """Create detailed context about the data files."""
        
        context_parts = []
        
        for filename, metadata in files_metadata.items():
            if metadata['file_type'] == 'csv':
                context_parts.append(f"""
**Dataset: {filename}**
- Records: {metadata['shape'][0]:,} rows × {metadata['shape'][1]} columns
- Business Fields: {', '.join(metadata['columns'])}
- Numeric Metrics: {', '.join(metadata['numeric_columns'])}
- Categorical Dimensions: {', '.join(metadata['categorical_columns'])}
- Data Quality: {sum(metadata['null_counts'].values()):,} missing values
- Sample Records: {json.dumps(metadata['sample_data'][:2], indent=2)}
""")
        
        return '\n'.join(context_parts)
    
    def _generate_notebook_header(self, notebook_name: str, analysis_plan: Dict[str, Any]) -> str:
        """Generate notebook header with metadata."""
        
        return f'''# Databricks notebook source
# MAGIC %md
# MAGIC # {notebook_name}
# MAGIC 
# MAGIC **Generated by:** Enhanced AI Business Analysis Agent  
# MAGIC **Created:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
# MAGIC **Domain:** {analysis_plan.get('domain', 'General').title()} Analytics  
# MAGIC **Purpose:** Comprehensive business analysis and insights generation
# MAGIC 
# MAGIC ---
# MAGIC 
# MAGIC ## 📊 Executive Summary
# MAGIC 
# MAGIC This notebook provides comprehensive business analysis including:
# MAGIC - Key Performance Indicators (KPIs)
# MAGIC - Customer behavior insights
# MAGIC - Revenue optimization opportunities
# MAGIC - Risk assessment and mitigation
# MAGIC - Strategic recommendations
# MAGIC - Predictive analytics and forecasting

# COMMAND ----------

# MAGIC %md
# MAGIC ## 🔧 Setup and Configuration

# COMMAND ----------

# Import required libraries
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pyspark.sql import SparkSession, functions as F
from pyspark.sql.types import *
from pyspark.ml.feature import VectorAssembler, StandardScaler
from pyspark.ml.clustering import KMeans
from pyspark.ml.regression import LinearRegression
from pyspark.ml.evaluation import RegressionEvaluator
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Initialize Spark session
spark = SparkSession.builder.appName("BusinessAnalysis_{notebook_name}").getOrCreate()

print("🚀 Business Analysis Environment Initialized")
print(f"📊 Analysis Type: {analysis_plan.get('domain', 'General').title()}")
print(f"⏰ Started at: {{datetime.now()}}")

# COMMAND ----------

'''
    
    def _generate_data_loading_section(self, files_metadata: Dict[str, Any]) -> str:
        """Generate data loading section for the notebook."""
        
        loading_code = '''# MAGIC %md
# MAGIC ## 📁 Data Loading and Initial Exploration

# COMMAND ----------

'''
        
        for filename, metadata in files_metadata.items():
            if metadata['file_type'] == 'csv':
                var_name = filename.replace('.csv', '').replace('-', '_').replace(' ', '_')
                
                loading_code += f'''# Load {filename}
print("📊 Loading {filename}...")
{var_name}_df = spark.read.csv("{metadata['dbfs_path']}", header=True, inferSchema=True)

# Basic data exploration
print(f"✅ {filename} loaded: {{{var_name}_df.count():,}} rows × {{{len(metadata['columns'])}}} columns")
print("📋 Schema:")
{var_name}_df.printSchema()

print("📊 Sample data:")
display({var_name}_df.limit(5))

print("📈 Basic statistics:")
display({var_name}_df.describe())

# COMMAND ----------

'''
        
        return loading_code
    
    def _parse_and_format_final_analysis(self, analysis_plan: str) -> str:
        """Parse and format the analysis plan into final notebook cells."""
        
        return f'''# MAGIC %md
# MAGIC ## 🎯 Business Analysis Sections

# COMMAND ----------

# MAGIC %md
# MAGIC ### 📊 Key Performance Indicators (KPIs)

# COMMAND ----------

{analysis_plan}

# COMMAND ----------

# MAGIC %md
# MAGIC ### 💡 Strategic Recommendations

# COMMAND ----------

print("📋 Analysis completed successfully!")
print(f"⏰ Finished at: {{datetime.now()}}")

# COMMAND ----------

'''
    
    def _add_final_code_blocks(self) -> str:
        """Add final code blocks to the notebook."""
        
        notebook_section = '''# MAGIC %md
# MAGIC ## 🔬 Final Analysis Results

# COMMAND ----------

'''
        
        for i, code_block in enumerate(self.final_code_blocks):
            notebook_section += f'''# MAGIC %md
# MAGIC ### {code_block['purpose']}

# COMMAND ----------

{code_block['code']}

# COMMAND ----------

'''
        
        return notebook_section
    
    def _generate_notebook_footer(self) -> str:
        """Generate notebook footer."""
        
        return '''# MAGIC %md
# MAGIC ---
# MAGIC 
# MAGIC ## 📋 Analysis Summary
# MAGIC 
# MAGIC This comprehensive business analysis provides:
# MAGIC 
# MAGIC 1. **Data-Driven Insights** - Quantitative analysis of key metrics
# MAGIC 2. **Business Intelligence** - Actionable recommendations for growth
# MAGIC 3. **Risk Assessment** - Identification of potential challenges
# MAGIC 4. **Strategic Direction** - Clear next steps for implementation
# MAGIC 
# MAGIC **Generated by Enhanced AI Business Analysis Agent**  
# MAGIC **Framework:** DeepAgents with Databricks Integration and Tool Tracing
'''
    
    # Template methods (same as original)
    def _get_ecommerce_template(self) -> Dict[str, str]:
        return {
            'focus_areas': [
                'Customer Lifetime Value (CLV)',
                'Product performance and profitability',
                'Cart abandonment analysis',
                'Seasonal trends and forecasting',
                'Customer segmentation',
                'Inventory optimization'
            ]
        }
    
    def _get_sales_template(self) -> Dict[str, str]:
        return {
            'focus_areas': [
                'Sales pipeline analysis',
                'Revenue forecasting',
                'Territory performance',
                'Sales rep productivity',
                'Deal conversion rates',
                'Quota attainment'
            ]
        }
    
    def _get_customer_template(self) -> Dict[str, str]:
        return {
            'focus_areas': [
                'Customer behavior patterns',
                'Churn prediction and prevention',
                'Satisfaction drivers',
                'Loyalty program effectiveness',
                'Customer journey optimization',
                'Retention strategies'
            ]
        }
    
    def _get_financial_template(self) -> Dict[str, str]:
        return {
            'focus_areas': [
                'Profitability analysis',
                'Cost optimization',
                'Budget variance analysis',
                'Cash flow forecasting',
                'ROI measurement',
                'Financial risk assessment'
            ]
        }
    
    def _get_marketing_template(self) -> Dict[str, str]:
        return {
            'focus_areas': [
                'Campaign performance',
                'Attribution modeling',
                'Customer acquisition cost',
                'Marketing mix optimization',
                'Brand sentiment analysis',
                'Channel effectiveness'
            ]
        }
    
    def _get_general_template(self) -> Dict[str, str]:
        return {
            'focus_areas': [
                'Descriptive analytics',
                'Trend analysis',
                'Correlation insights',
                'Anomaly detection',
                'Predictive modeling',
                'Performance benchmarking'
            ]
        }
