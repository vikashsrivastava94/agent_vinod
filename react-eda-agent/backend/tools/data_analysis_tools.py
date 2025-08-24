#!/usr/bin/env python3
"""
Enhanced Data Analysis Tools with Comprehensive EDA Capabilities
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import io
import base64
from typing import Dict, List, Any, Optional, Tuple
import json
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

class DataAnalysisTool:
    """Comprehensive data analysis tool with visualization capabilities"""
    
    def __init__(self):
        self.name = "data_analysis_tool"
        self.description = "Performs comprehensive exploratory data analysis with visualizations"
        
    def load_data(self, file_path: str) -> pd.DataFrame:
        """Load data from various file formats"""
        try:
            if file_path.endswith('.csv'):
                df = pd.read_csv(file_path)
            elif file_path.endswith(('.xlsx', '.xls')):
                df = pd.read_excel(file_path)
            elif file_path.endswith('.json'):
                df = pd.read_json(file_path)
            elif file_path.endswith('.parquet'):
                df = pd.read_parquet(file_path)
            elif file_path.endswith('.tsv'):
                df = pd.read_csv(file_path, sep='\t')
            else:
                raise ValueError(f"Unsupported file format: {file_path}")
            
            return df
        except Exception as e:
            raise Exception(f"Error loading data from {file_path}: {str(e)}")
    
    def basic_info(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Get basic information about the dataset"""
        info = {
            "shape": df.shape,
            "columns": list(df.columns),
            "dtypes": df.dtypes.to_dict(),
            "memory_usage": df.memory_usage(deep=True).sum(),
            "null_counts": df.isnull().sum().to_dict(),
            "null_percentages": (df.isnull().sum() / len(df) * 100).to_dict()
        }
        return info
    
    def statistical_summary(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Generate comprehensive statistical summary"""
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        categorical_cols = df.select_dtypes(include=['object', 'category']).columns
        
        summary = {
            "numeric_summary": {},
            "categorical_summary": {},
            "correlations": {},
            "outliers": {}
        }
        
        # Numeric summary
        if len(numeric_cols) > 0:
            summary["numeric_summary"] = df[numeric_cols].describe().to_dict()
            
            # Correlation matrix
            if len(numeric_cols) > 1:
                corr_matrix = df[numeric_cols].corr()
                summary["correlations"] = corr_matrix.to_dict()
            
            # Outlier detection using IQR method
            for col in numeric_cols:
                Q1 = df[col].quantile(0.25)
                Q3 = df[col].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                outliers = df[(df[col] < lower_bound) | (df[col] > upper_bound)]
                summary["outliers"][col] = {
                    "count": len(outliers),
                    "percentage": len(outliers) / len(df) * 100,
                    "bounds": {"lower": lower_bound, "upper": upper_bound}
                }
        
        # Categorical summary
        if len(categorical_cols) > 0:
            for col in categorical_cols:
                value_counts = df[col].value_counts()
                summary["categorical_summary"][col] = {
                    "unique_count": df[col].nunique(),
                    "most_frequent": value_counts.index[0] if len(value_counts) > 0 else None,
                    "most_frequent_count": value_counts.iloc[0] if len(value_counts) > 0 else 0,
                    "value_counts": value_counts.head(10).to_dict()
                }
        
        return summary
    
    def create_visualizations(self, df: pd.DataFrame) -> Dict[str, str]:
        """Create comprehensive visualizations"""
        visualizations = {}
        
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        categorical_cols = df.select_dtypes(include=['object', 'category']).columns
        
        # 1. Distribution plots for numeric columns
        if len(numeric_cols) > 0:
            fig = make_subplots(
                rows=min(3, len(numeric_cols)), 
                cols=min(2, len(numeric_cols)),
                subplot_titles=[f"Distribution of {col}" for col in numeric_cols[:6]]
            )
            
            for i, col in enumerate(numeric_cols[:6]):
                row = i // 2 + 1
                col_pos = i % 2 + 1
                
                fig.add_trace(
                    go.Histogram(x=df[col], name=col, showlegend=False),
                    row=row, col=col_pos
                )
            
            fig.update_layout(height=600, title_text="Numeric Distributions")
            visualizations["distributions"] = fig.to_json()
        
        # 2. Correlation heatmap
        if len(numeric_cols) > 1:
            corr_matrix = df[numeric_cols].corr()
            fig = go.Figure(data=go.Heatmap(
                z=corr_matrix.values,
                x=corr_matrix.columns,
                y=corr_matrix.columns,
                colorscale='RdBu',
                zmid=0
            ))
            fig.update_layout(title="Correlation Heatmap", height=500)
            visualizations["correlation_heatmap"] = fig.to_json()
        
        # 3. Box plots for outlier detection
        if len(numeric_cols) > 0:
            fig = go.Figure()
            for col in numeric_cols[:5]:  # Limit to 5 columns
                fig.add_trace(go.Box(y=df[col], name=col))
            fig.update_layout(title="Box Plots for Outlier Detection", height=400)
            visualizations["box_plots"] = fig.to_json()
        
        # 4. Categorical value counts
        if len(categorical_cols) > 0:
            col = categorical_cols[0]  # Take first categorical column
            value_counts = df[col].value_counts().head(10)
            fig = go.Figure(data=[
                go.Bar(x=value_counts.index, y=value_counts.values)
            ])
            fig.update_layout(title=f"Top 10 Values in {col}", height=400)
            visualizations["categorical_counts"] = fig.to_json()
        
        # 5. Missing values heatmap
        if df.isnull().sum().sum() > 0:
            missing_data = df.isnull()
            fig = go.Figure(data=go.Heatmap(
                z=missing_data.values,
                x=missing_data.columns,
                y=list(range(len(missing_data))),
                colorscale=[[0, 'white'], [1, 'red']],
                showscale=False
            ))
            fig.update_layout(title="Missing Values Pattern", height=400)
            visualizations["missing_values"] = fig.to_json()
        
        return visualizations
    
    def generate_insights(self, df: pd.DataFrame, stats: Dict[str, Any]) -> List[str]:
        """Generate data-driven insights"""
        insights = []
        
        # Dataset size insights
        rows, cols = df.shape
        insights.append(f"📊 Dataset contains {rows:,} rows and {cols} columns")
        
        # Missing data insights
        total_missing = df.isnull().sum().sum()
        if total_missing > 0:
            missing_pct = (total_missing / (rows * cols)) * 100
            insights.append(f"🔍 {missing_pct:.1f}% of data is missing ({total_missing:,} values)")
        else:
            insights.append("✅ No missing values detected")
        
        # Data type insights
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        categorical_cols = df.select_dtypes(include=['object', 'category']).columns
        
        insights.append(f"🔢 {len(numeric_cols)} numeric columns, {len(categorical_cols)} categorical columns")
        
        # Correlation insights
        if len(numeric_cols) > 1:
            corr_matrix = df[numeric_cols].corr()
            # Find highest correlations (excluding diagonal)
            corr_pairs = []
            for i in range(len(corr_matrix.columns)):
                for j in range(i+1, len(corr_matrix.columns)):
                    corr_pairs.append((
                        corr_matrix.columns[i],
                        corr_matrix.columns[j],
                        abs(corr_matrix.iloc[i, j])
                    ))
            
            if corr_pairs:
                highest_corr = max(corr_pairs, key=lambda x: x[2])
                if highest_corr[2] > 0.7:
                    insights.append(f"🔗 Strong correlation detected: {highest_corr[0]} ↔ {highest_corr[1]} ({highest_corr[2]:.2f})")
        
        # Outlier insights
        if "outliers" in stats:
            high_outlier_cols = [col for col, info in stats["outliers"].items() if info["percentage"] > 5]
            if high_outlier_cols:
                insights.append(f"⚠️ High outlier percentage in: {', '.join(high_outlier_cols)}")
        
        # Categorical insights
        if len(categorical_cols) > 0:
            for col in categorical_cols[:3]:  # Check first 3 categorical columns
                unique_count = df[col].nunique()
                if unique_count == len(df):
                    insights.append(f"🆔 {col} appears to be a unique identifier")
                elif unique_count < 10:
                    insights.append(f"📋 {col} has {unique_count} categories")
        
        return insights
    
    def analyze(self, file_paths: List[str], user_query: str = "") -> Dict[str, Any]:
        """Perform comprehensive analysis on data files"""
        try:
            results = {
                "analysis_summary": {},
                "datasets": {},
                "visualizations": {},
                "insights": [],
                "recommendations": [],
                "timestamp": datetime.now().isoformat()
            }
            
            for file_path in file_paths:
                filename = file_path.split('/')[-1]
                
                # Load data
                df = self.load_data(file_path)
                
                # Basic info
                basic_info = self.basic_info(df)
                
                # Statistical summary
                stats = self.statistical_summary(df)
                
                # Create visualizations
                visualizations = self.create_visualizations(df)
                
                # Generate insights
                insights = self.generate_insights(df, stats)
                
                # Store results
                results["datasets"][filename] = {
                    "basic_info": basic_info,
                    "statistical_summary": stats,
                    "sample_data": df.head().to_dict('records'),
                    "insights": insights
                }
                
                results["visualizations"][filename] = visualizations
                results["insights"].extend(insights)
            
            # Generate recommendations
            results["recommendations"] = self._generate_recommendations(results)
            
            # Create analysis summary
            results["analysis_summary"] = self._create_analysis_summary(results)
            
            return results
            
        except Exception as e:
            raise Exception(f"Analysis failed: {str(e)}")
    
    def _generate_recommendations(self, results: Dict[str, Any]) -> List[str]:
        """Generate actionable recommendations"""
        recommendations = []
        
        for filename, dataset in results["datasets"].items():
            # Missing data recommendations
            null_counts = dataset["basic_info"]["null_counts"]
            high_missing_cols = [col for col, count in null_counts.items() if count > 0]
            
            if high_missing_cols:
                recommendations.append(f"📋 Consider handling missing values in {filename}: {', '.join(high_missing_cols[:3])}")
            
            # Outlier recommendations
            if "outliers" in dataset["statistical_summary"]:
                high_outlier_cols = [
                    col for col, info in dataset["statistical_summary"]["outliers"].items() 
                    if info["percentage"] > 10
                ]
                if high_outlier_cols:
                    recommendations.append(f"🎯 Investigate outliers in {filename}: {', '.join(high_outlier_cols)}")
            
            # Data type recommendations
            dtypes = dataset["basic_info"]["dtypes"]
            object_cols = [col for col, dtype in dtypes.items() if dtype == 'object']
            if object_cols:
                recommendations.append(f"🔄 Consider converting data types for better analysis: {', '.join(object_cols[:2])}")
        
        # General recommendations
        recommendations.extend([
            "📊 Create additional visualizations for deeper insights",
            "🔍 Perform feature engineering based on correlations",
            "📈 Consider time series analysis if temporal data exists",
            "🎯 Apply machine learning models for predictive analysis"
        ])
        
        return recommendations[:8]  # Limit to 8 recommendations
    
    def _create_analysis_summary(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Create a high-level analysis summary"""
        total_datasets = len(results["datasets"])
        total_insights = len(results["insights"])
        total_visualizations = sum(len(viz) for viz in results["visualizations"].values())
        
        summary = {
            "datasets_analyzed": total_datasets,
            "insights_generated": total_insights,
            "visualizations_created": total_visualizations,
            "analysis_quality": "comprehensive" if total_insights > 5 else "basic",
            "key_findings": results["insights"][:5],  # Top 5 insights
            "next_steps": results["recommendations"][:3]  # Top 3 recommendations
        }
        
        return summary

# Tool instance
data_analysis_tool = DataAnalysisTool()
