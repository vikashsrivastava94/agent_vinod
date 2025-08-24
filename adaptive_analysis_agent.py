#!/usr/bin/env python3
"""
Adaptive Analysis Agent - Adjusts analysis scope based on user request complexity
"""

import re
from typing import Dict, List, Any, Optional
from enhanced_business_analysis_agent import EnhancedBusinessAnalysisAgent
from bedrock_integration import invoke_model

class AdaptiveAnalysisAgent(EnhancedBusinessAnalysisAgent):
    """Enhanced agent that adapts analysis scope based on user request."""
    
    def __init__(self, model_name: str = "Claude 3.5 Sonnet", databricks_client = None):
        super().__init__(model_name, databricks_client)
        
        # Analysis scope templates
        self.analysis_scopes = {
            'simple': {
                'sections': ['Basic Statistics', 'Key Insights'],
                'max_tokens': 1500,
                'description': 'Quick analysis for simple questions'
            },
            'standard': {
                'sections': ['Executive Summary', 'Key Metrics', 'Insights', 'Recommendations'],
                'max_tokens': 2500,
                'description': 'Standard business analysis'
            },
            'comprehensive': {
                'sections': [
                    'Executive Summary', 'Business Metrics Analysis', 
                    'Customer/Market Insights', 'Revenue Analysis', 
                    'Risk Assessment', 'Strategic Recommendations',
                    'Competitive Intelligence', 'Forecasting & Predictions'
                ],
                'max_tokens': 4000,
                'description': 'Full comprehensive analysis'
            }
        }
    
    def determine_analysis_scope(self, business_context: str, files_metadata: Dict[str, Any]) -> str:
        """Determine the appropriate analysis scope based on user request."""
        
        trace = self.tool_tracker.start_tool(
            "determine_analysis_scope", 
            "Analyze user request to determine appropriate analysis depth"
        )
        
        try:
            # Simple keyword-based analysis scope detection
            context_lower = business_context.lower()
            
            # Simple question indicators
            simple_indicators = [
                'what is', 'how many', 'show me', 'quick look', 'simple analysis',
                'basic stats', 'summary of', 'overview of', 'just want to see',
                'quick question', 'simple question', 'basic info'
            ]
            
            # Comprehensive analysis indicators
            comprehensive_indicators = [
                'comprehensive', 'detailed analysis', 'full analysis', 'deep dive',
                'strategic', 'forecasting', 'prediction', 'competitive analysis',
                'risk assessment', 'business intelligence', 'executive summary',
                'actionable recommendations', 'growth opportunities', 'market insights'
            ]
            
            # Standard analysis indicators
            standard_indicators = [
                'analyze', 'insights', 'trends', 'patterns', 'performance',
                'metrics', 'kpi', 'business analysis', 'understand'
            ]
            
            # Count indicators
            simple_score = sum(1 for indicator in simple_indicators if indicator in context_lower)
            comprehensive_score = sum(1 for indicator in comprehensive_indicators if indicator in context_lower)
            standard_score = sum(1 for indicator in standard_indicators if indicator in context_lower)
            
            # Consider request length (shorter requests tend to be simpler)
            word_count = len(business_context.split())
            
            # Determine scope
            if simple_score > 0 and word_count < 20:
                scope = 'simple'
            elif comprehensive_score > 0 or word_count > 50:
                scope = 'comprehensive'
            elif standard_score > 0 or word_count > 20:
                scope = 'standard'
            else:
                # Default based on data complexity
                total_columns = sum(len(metadata.get('columns', [])) for metadata in files_metadata.values())
                if total_columns > 20:
                    scope = 'comprehensive'
                elif total_columns > 10:
                    scope = 'standard'
                else:
                    scope = 'simple'
            
            self.tool_tracker.complete_current_tool(scope)
            return scope
            
        except Exception as e:
            self.tool_tracker.complete_current_tool(error=str(e))
            return 'standard'  # Default fallback
    
    def generate_adaptive_analysis(self, files_metadata: Dict[str, Any], 
                                 business_context: str = "", 
                                 cluster_id: str = None,
                                 force_scope: str = None) -> Dict[str, Any]:
        """Generate analysis with adaptive scope based on user request."""
        
        # Determine analysis scope
        if force_scope and force_scope in self.analysis_scopes:
            scope = force_scope
        else:
            scope = self.determine_analysis_scope(business_context, files_metadata)
        
        scope_config = self.analysis_scopes[scope]
        
        trace = self.tool_tracker.start_tool(
            "generate_adaptive_analysis", 
            f"Generate {scope} analysis based on user request complexity"
        )
        
        try:
            domain = self.detect_business_domain(files_metadata)
            files_context = self._create_detailed_context(files_metadata)
            
            # Adaptive system prompt based on scope
            if scope == 'simple':
                system_prompt = f"""You are a data analyst providing quick insights for a simple question about {domain} data.

Business Context: {business_context}

Available Data:
{files_context}

Provide a focused, concise analysis that directly answers the user's question. Keep it simple and actionable."""

                prompt = f"""Answer the user's question about this {domain} data with a simple, focused analysis.

User Question: {business_context}

Provide:
1. **Direct Answer** - Address the specific question asked
2. **Key Statistics** - Relevant numbers and metrics
3. **Quick Insights** - 2-3 main takeaways
4. **Simple Visualization** - One chart if helpful

Keep the analysis concise and directly relevant to the question asked.
Include only essential PySpark code for the specific analysis needed."""

            elif scope == 'standard':
                system_prompt = f"""You are a business analyst providing standard analysis for {domain} data.

Business Context: {business_context}

Available Data:
{files_context}

Provide a balanced analysis that covers key business metrics and actionable insights."""

                prompt = f"""Create a standard business analysis for this {domain} data.

Business Context: {business_context}

Include:
1. **Executive Summary** - Key findings overview
2. **Key Metrics** - Important business indicators
3. **Main Insights** - Patterns and trends discovered
4. **Recommendations** - 3-5 actionable next steps

Provide relevant PySpark code and visualizations for each section."""

            else:  # comprehensive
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

            # Generate analysis with appropriate scope
            analysis_plan = invoke_model(
                model_name=self.model_name,
                prompt=prompt,
                temperature=0.1,
                max_tokens=scope_config['max_tokens'],
                system_prompt=system_prompt
            )
            
            result = {
                'domain': domain,
                'analysis_plan': analysis_plan,
                'files_context': files_context,
                'analysis_scope': scope,
                'scope_description': scope_config['description'],
                'sections_included': scope_config['sections'],
                'timestamp': datetime.now()
            }
            
            self.tool_tracker.complete_current_tool(result)
            
            # Execute appropriate level of exploratory analysis
            if cluster_id and self.databricks_client:
                if scope == 'simple':
                    self._execute_simple_exploration(files_metadata, cluster_id)
                elif scope == 'standard':
                    self._execute_standard_exploration(files_metadata, cluster_id)
                else:
                    self._execute_comprehensive_exploration(files_metadata, cluster_id)
            
            return result
            
        except Exception as e:
            error_msg = f"Failed to generate {scope} analysis: {str(e)}"
            self.tool_tracker.complete_current_tool(error=error_msg)
            return {
                'error': error_msg,
                'domain': 'general',
                'analysis_scope': scope,
                'timestamp': datetime.now()
            }
    
    def _execute_simple_exploration(self, files_metadata: Dict[str, Any], cluster_id: str):
        """Execute minimal exploratory analysis for simple requests."""
        
        for filename, metadata in files_metadata.items():
            if metadata['file_type'] == 'csv':
                var_name = filename.replace('.csv', '').replace('-', '_').replace(' ', '_')
                
                # Just basic data overview
                simple_code = f"""
# Quick data overview for {filename}
{var_name}_df = spark.read.csv("{metadata['dbfs_path']}", header=True, inferSchema=True)
print(f"Dataset: {{{var_name}_df.count()}} rows, {{len({var_name}_df.columns)}} columns")
{var_name}_df.show(3)
"""
                
                self.execute_code_with_trace(
                    simple_code, 
                    f"Quick overview of {filename}", 
                    cluster_id, 
                    is_final=False
                )
                break  # Only analyze first file for simple requests
    
    def _execute_standard_exploration(self, files_metadata: Dict[str, Any], cluster_id: str):
        """Execute standard exploratory analysis."""
        
        for filename, metadata in files_metadata.items():
            if metadata['file_type'] == 'csv':
                var_name = filename.replace('.csv', '').replace('-', '_').replace(' ', '_')
                
                # Standard exploration
                standard_code = f"""
# Standard exploration of {filename}
{var_name}_df = spark.read.csv("{metadata['dbfs_path']}", header=True, inferSchema=True)
print(f"Dataset shape: {{{var_name}_df.count()}} rows")
print("Schema:")
{var_name}_df.printSchema()
print("Basic statistics:")
{var_name}_df.describe().show()
"""
                
                self.execute_code_with_trace(
                    standard_code, 
                    f"Standard exploration of {filename}", 
                    cluster_id, 
                    is_final=False
                )
    
    def _execute_comprehensive_exploration(self, files_metadata: Dict[str, Any], cluster_id: str):
        """Execute comprehensive exploratory analysis (same as original)."""
        
        for filename, metadata in files_metadata.items():
            if metadata['file_type'] == 'csv':
                var_name = filename.replace('.csv', '').replace('-', '_').replace(' ', '_')
                
                # Comprehensive exploration
                comprehensive_code = f"""
# Comprehensive exploration of {filename}
{var_name}_df = spark.read.csv("{metadata['dbfs_path']}", header=True, inferSchema=True)
print(f"Dataset shape: {{{var_name}_df.count()}} rows")
print("Schema:")
{var_name}_df.printSchema()
print("Sample data:")
{var_name}_df.show(5)
print("Basic statistics:")
{var_name}_df.describe().show()
print("Null value analysis:")
{var_name}_df.select([F.count(F.when(F.col(c).isNull(), c)).alias(c) for c in {var_name}_df.columns]).show()
"""
                
                self.execute_code_with_trace(
                    comprehensive_code, 
                    f"Comprehensive exploration of {filename}", 
                    cluster_id, 
                    is_final=False
                )
    
    def create_adaptive_notebook(self, analysis_result: Dict[str, Any], 
                               files_metadata: Dict[str, Any],
                               notebook_name: str) -> str:
        """Create notebook adapted to the analysis scope."""
        
        scope = analysis_result.get('analysis_scope', 'standard')
        
        trace = self.tool_tracker.start_tool(
            "create_adaptive_notebook", 
            f"Generate {scope} Databricks notebook with appropriate level of detail"
        )
        
        try:
            if scope == 'simple':
                notebook_content = self._generate_simple_notebook(
                    notebook_name, analysis_result, files_metadata
                )
            elif scope == 'standard':
                notebook_content = self._generate_standard_notebook(
                    notebook_name, analysis_result, files_metadata
                )
            else:
                notebook_content = self.create_consolidated_notebook(
                    analysis_result, files_metadata, notebook_name
                )
            
            self.tool_tracker.complete_current_tool({"notebook_length": len(notebook_content)})
            return notebook_content
            
        except Exception as e:
            self.tool_tracker.complete_current_tool(error=str(e))
            return f"# Error generating {scope} notebook: {str(e)}"
    
    def _generate_simple_notebook(self, notebook_name: str, analysis_result: Dict[str, Any], 
                                files_metadata: Dict[str, Any]) -> str:
        """Generate a simple, focused notebook."""
        
        return f'''# Databricks notebook source
# MAGIC %md
# MAGIC # {notebook_name} - Quick Analysis
# MAGIC 
# MAGIC **Generated by:** Adaptive AI Analysis Agent  
# MAGIC **Analysis Scope:** Simple ({analysis_result.get('scope_description', 'Quick analysis')})  
# MAGIC **Created:** {analysis_result.get('timestamp', 'Unknown').strftime('%Y-%m-%d %H:%M:%S') if hasattr(analysis_result.get('timestamp'), 'strftime') else 'Unknown'}
# MAGIC 
# MAGIC This notebook provides a focused analysis to answer your specific question.

# COMMAND ----------

# MAGIC %md
# MAGIC ## 🔧 Setup

# COMMAND ----------

import pandas as pd
import numpy as np
from pyspark.sql import functions as F
from datetime import datetime

print("🚀 Simple Analysis Environment Ready")

# COMMAND ----------

{self._generate_simple_data_loading(files_metadata)}

# COMMAND ----------

# MAGIC %md
# MAGIC ## 📊 Analysis Results

# COMMAND ----------

{analysis_result.get('analysis_plan', '# Analysis results will appear here')}

# COMMAND ----------

# MAGIC %md
# MAGIC ---
# MAGIC **Simple Analysis Complete** | Generated by Adaptive AI Analysis Agent
'''
    
    def _generate_standard_notebook(self, notebook_name: str, analysis_result: Dict[str, Any], 
                                  files_metadata: Dict[str, Any]) -> str:
        """Generate a standard business analysis notebook."""
        
        return f'''# Databricks notebook source
# MAGIC %md
# MAGIC # {notebook_name} - Business Analysis
# MAGIC 
# MAGIC **Generated by:** Adaptive AI Analysis Agent  
# MAGIC **Analysis Scope:** Standard ({analysis_result.get('scope_description', 'Standard business analysis')})  
# MAGIC **Domain:** {analysis_result.get('domain', 'General').title()} Analytics  
# MAGIC **Created:** {analysis_result.get('timestamp', 'Unknown').strftime('%Y-%m-%d %H:%M:%S') if hasattr(analysis_result.get('timestamp'), 'strftime') else 'Unknown'}
# MAGIC 
# MAGIC This notebook provides standard business analysis with key metrics and actionable insights.

# COMMAND ----------

# MAGIC %md
# MAGIC ## 🔧 Setup and Configuration

# COMMAND ----------

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pyspark.sql import functions as F
from pyspark.sql.types import *
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

print("🚀 Standard Business Analysis Environment Ready")
print(f"📊 Analysis Type: {analysis_result.get('domain', 'General').title()}")

# COMMAND ----------

{self._generate_data_loading_section(files_metadata)}

# COMMAND ----------

# MAGIC %md
# MAGIC ## 📊 Business Analysis

# COMMAND ----------

{analysis_result.get('analysis_plan', '# Analysis results will appear here')}

# COMMAND ----------

# MAGIC %md
# MAGIC ---
# MAGIC **Standard Business Analysis** | Generated by Adaptive AI Analysis Agent
'''
    
    def _generate_simple_data_loading(self, files_metadata: Dict[str, Any]) -> str:
        """Generate simple data loading code."""
        
        loading_code = "# MAGIC %md\n# MAGIC ## 📁 Data Loading\n\n# COMMAND ----------\n\n"
        
        # Only load the first file for simple analysis
        for filename, metadata in list(files_metadata.items())[:1]:
            if metadata['file_type'] == 'csv':
                var_name = filename.replace('.csv', '').replace('-', '_').replace(' ', '_')
                loading_code += f'''# Load {filename}
{var_name}_df = spark.read.csv("{metadata['dbfs_path']}", header=True, inferSchema=True)
print(f"✅ Loaded {{filename}}: {{{var_name}_df.count():,}} rows")
display({var_name}_df.limit(5))

# COMMAND ----------

'''
        
        return loading_code
