#!/usr/bin/env python3
"""
Business Analysis Agent for In-Depth Data Analysis
Generates comprehensive business insights and creates consolidated Databricks notebooks.
"""

import json
import time
from datetime import datetime
from typing import Dict, List, Any, Optional
from bedrock_integration import invoke_model

class BusinessAnalysisAgent:
    """Agent for generating comprehensive business analysis."""
    
    def __init__(self, model_name: str = "Claude 3.5 Sonnet"):
        self.model_name = model_name
        self.analysis_templates = {
            'ecommerce': self._get_ecommerce_template(),
            'sales': self._get_sales_template(),
            'customer': self._get_customer_template(),
            'financial': self._get_financial_template(),
            'marketing': self._get_marketing_template(),
            'general': self._get_general_template()
        }
    
    def detect_business_domain(self, files_metadata: Dict[str, Any]) -> str:
        """Detect the business domain based on file metadata."""
        
        all_columns = []
        for filename, metadata in files_metadata.items():
            if 'columns' in metadata:
                all_columns.extend([col.lower() for col in metadata['columns']])
        
        column_text = ' '.join(all_columns)
        
        # Domain detection based on column names
        if any(word in column_text for word in ['order', 'product', 'cart', 'purchase', 'sku']):
            return 'ecommerce'
        elif any(word in column_text for word in ['sales', 'revenue', 'deal', 'quota', 'pipeline']):
            return 'sales'
        elif any(word in column_text for word in ['customer', 'user', 'client', 'segment']):
            return 'customer'
        elif any(word in column_text for word in ['amount', 'cost', 'profit', 'expense', 'budget']):
            return 'financial'
        elif any(word in column_text for word in ['campaign', 'ad', 'click', 'impression', 'conversion']):
            return 'marketing'
        else:
            return 'general'
    
    def generate_comprehensive_analysis(self, files_metadata: Dict[str, Any], 
                                      business_context: str = "") -> Dict[str, Any]:
        """Generate comprehensive business analysis plan."""
        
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

        try:
            analysis_plan = invoke_model(
                model_name=self.model_name,
                prompt=prompt,
                temperature=0.1,
                max_tokens=4000,
                system_prompt=system_prompt
            )
            
            return {
                'domain': domain,
                'analysis_plan': analysis_plan,
                'files_context': files_context,
                'timestamp': datetime.now()
            }
            
        except Exception as e:
            return {
                'error': f"Failed to generate analysis plan: {str(e)}",
                'domain': domain,
                'timestamp': datetime.now()
            }
    
    def create_consolidated_notebook(self, analysis_plan: Dict[str, Any], 
                                   files_metadata: Dict[str, Any],
                                   notebook_name: str) -> str:
        """Create a consolidated Databricks notebook with all analysis code."""
        
        notebook_content = self._generate_notebook_header(notebook_name, analysis_plan)
        
        # Add data loading section
        notebook_content += self._generate_data_loading_section(files_metadata)
        
        # Add analysis sections
        if 'analysis_plan' in analysis_plan:
            notebook_content += self._parse_and_format_analysis(analysis_plan['analysis_plan'])
        
        # Add footer
        notebook_content += self._generate_notebook_footer()
        
        return notebook_content
    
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
# MAGIC **Generated by:** AI Business Analysis Agent  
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
print(f"✅ {filename} loaded: {{{var_name}_df.count():,}} rows × {{{var_name}_df.count():,}} columns")
print("📋 Schema:")
{var_name}_df.printSchema()

print("📊 Sample data:")
display({var_name}_df.limit(5))

print("📈 Basic statistics:")
display({var_name}_df.describe())

# COMMAND ----------

'''
        
        return loading_code
    
    def _parse_and_format_analysis(self, analysis_plan: str) -> str:
        """Parse and format the analysis plan into notebook cells."""
        
        # This is a simplified version - in practice, you'd parse the analysis plan
        # and create structured notebook cells
        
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
# MAGIC **Generated by AI Business Analysis Agent**  
# MAGIC **Framework:** DeepAgents with Databricks Integration
'''
    
    def _get_ecommerce_template(self) -> Dict[str, str]:
        """Get e-commerce analysis template."""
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
        """Get sales analysis template."""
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
        """Get customer analysis template."""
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
        """Get financial analysis template."""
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
        """Get marketing analysis template."""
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
        """Get general analysis template."""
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
