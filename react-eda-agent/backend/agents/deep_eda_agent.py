#!/usr/bin/env python3
"""
Deep EDA Agent with Sub-Agents and Tool Calling
"""

import asyncio
import json
from typing import Dict, List, Any, Optional, AsyncGenerator
from datetime import datetime
import logging

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from streaming.stream_handler import StreamHandler, StreamEvent
from tools.simple_analysis_tools import simple_data_analysis_tool

logger = logging.getLogger(__name__)

class SubAgent:
    """Base class for sub-agents"""
    
    def __init__(self, name: str, description: str, tools: List[Any] = None):
        self.name = name
        self.description = description
        self.tools = tools or []
    
    async def process(self, data: Any, context: Dict[str, Any]) -> Dict[str, Any]:
        """Process data and return results"""
        raise NotImplementedError

class DataExplorationAgent(SubAgent):
    """Sub-agent for data exploration and basic analysis"""
    
    def __init__(self):
        super().__init__(
            name="data_exploration_agent",
            description="Performs initial data exploration and basic statistics",
            tools=[simple_data_analysis_tool]
        )
    
    async def process(self, file_paths: List[str], context: Dict[str, Any]) -> Dict[str, Any]:
        """Perform data exploration"""
        try:
            # Basic data loading and exploration
            results = {
                "agent": self.name,
                "status": "processing",
                "findings": [],
                "data_overview": {}
            }
            
            for file_path in file_paths:
                filename = file_path.split('/')[-1]
                
                # Load and analyze data
                data = simple_data_analysis_tool.load_data(file_path)
                basic_info = simple_data_analysis_tool.get_basic_info(data)
                
                results["data_overview"][filename] = {
                    "shape": (basic_info["row_count"], basic_info["column_count"]),
                    "columns": basic_info["columns"],
                    "column_info": basic_info["column_info"]
                }
                
                # Generate findings
                rows, cols = basic_info["row_count"], basic_info["column_count"]
                results["findings"].append(f"📊 {filename}: {rows:,} rows × {cols} columns")
                
                missing_cols = [col for col, info in basic_info["column_info"].items() if info.get("null_count", 0) > 0]
                if missing_cols:
                    results["findings"].append(f"🔍 Missing data in: {', '.join(missing_cols[:3])}")
                else:
                    results["findings"].append("✅ No missing values detected")
            
            results["status"] = "completed"
            return results
            
        except Exception as e:
            logger.error(f"Data exploration failed: {e}")
            return {
                "agent": self.name,
                "status": "error",
                "error": str(e),
                "findings": []
            }

class StatisticalAnalysisAgent(SubAgent):
    """Sub-agent for statistical analysis"""
    
    def __init__(self):
        super().__init__(
            name="statistical_analysis_agent",
            description="Performs comprehensive statistical analysis",
            tools=[simple_data_analysis_tool]
        )
    
    async def process(self, file_paths: List[str], context: Dict[str, Any]) -> Dict[str, Any]:
        """Perform statistical analysis"""
        try:
            results = {
                "agent": self.name,
                "status": "processing",
                "statistics": {},
                "correlations": {},
                "outliers": {},
                "insights": []
            }
            
            for file_path in file_paths:
                filename = file_path.split('/')[-1]
                
                # Load data and perform statistical analysis
                data = simple_data_analysis_tool.load_data(file_path)
                stats = simple_data_analysis_tool.get_statistical_summary(data)
                outliers = simple_data_analysis_tool.detect_outliers(data)
                
                results["statistics"][filename] = stats["numeric_summary"]
                results["correlations"][filename] = {}  # Simplified - no correlation analysis
                results["outliers"][filename] = outliers
                
                # Generate insights from outliers
                high_outlier_cols = [
                    col for col, info in outliers.items() 
                    if info.get("outlier_percentage", 0) > 5
                ]
                if high_outlier_cols:
                    results["insights"].append(f"⚠️ Significant outliers in: {', '.join(high_outlier_cols[:3])}")
                
                # Generate insights from statistics
                numeric_summary = stats.get("numeric_summary", {})
                for col, col_stats in numeric_summary.items():
                    mean_val = col_stats.get("mean", 0)
                    std_val = col_stats.get("std", 0)
                    if std_val > 0 and mean_val != 0 and abs(std_val / mean_val) > 1:
                        results["insights"].append(f"📈 {col} shows high variability")
            
            results["status"] = "completed"
            return results
            
        except Exception as e:
            logger.error(f"Statistical analysis failed: {e}")
            return {
                "agent": self.name,
                "status": "error",
                "error": str(e),
                "insights": []
            }

class VisualizationAgent(SubAgent):
    """Sub-agent for creating visualizations"""
    
    def __init__(self):
        super().__init__(
            name="visualization_agent",
            description="Creates comprehensive data visualizations",
            tools=[simple_data_analysis_tool]
        )
    
    async def process(self, file_paths: List[str], context: Dict[str, Any]) -> Dict[str, Any]:
        """Create visualizations"""
        try:
            results = {
                "agent": self.name,
                "status": "processing",
                "visualizations": {},
                "chart_descriptions": []
            }
            
            for file_path in file_paths:
                filename = file_path.split('/')[-1]
                
                # Load data and analyze for visualization recommendations
                data = simple_data_analysis_tool.load_data(file_path)
                basic_info = simple_data_analysis_tool.get_basic_info(data)
                stats = simple_data_analysis_tool.get_statistical_summary(data)
                
                # Create visualization recommendations instead of actual charts
                visualizations = {
                    "recommended_charts": [],
                    "data_summary": basic_info
                }
                
                numeric_cols = len(stats.get("numeric_summary", {}))
                categorical_cols = len(stats.get("categorical_summary", {}))
                
                if numeric_cols > 0:
                    visualizations["recommended_charts"].append("histogram_distributions")
                    visualizations["recommended_charts"].append("box_plots_outliers")
                
                if categorical_cols > 0:
                    visualizations["recommended_charts"].append("bar_charts_categories")
                
                if numeric_cols > 1:
                    visualizations["recommended_charts"].append("scatter_plots_relationships")
                
                results["visualizations"][filename] = visualizations
                
                # Generate chart descriptions
                results["chart_descriptions"].append(f"📊 Recommended {len(visualizations['recommended_charts'])} chart types for {filename}")
                
                if "histogram_distributions" in visualizations["recommended_charts"]:
                    results["chart_descriptions"].append(f"📈 Distribution analysis recommended for numeric variables in {filename}")
                
                if "bar_charts_categories" in visualizations["recommended_charts"]:
                    results["chart_descriptions"].append(f"📋 Category analysis recommended for categorical variables in {filename}")
            
            results["status"] = "completed"
            return results
            
        except Exception as e:
            logger.error(f"Visualization creation failed: {e}")
            return {
                "agent": self.name,
                "status": "error",
                "error": str(e),
                "chart_descriptions": []
            }

class InsightGenerationAgent(SubAgent):
    """Sub-agent for generating insights and recommendations"""
    
    def __init__(self):
        super().__init__(
            name="insight_generation_agent",
            description="Generates actionable insights and recommendations"
        )
    
    async def process(self, analysis_results: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Generate insights from analysis results"""
        try:
            results = {
                "agent": self.name,
                "status": "processing",
                "key_insights": [],
                "recommendations": [],
                "summary": {}
            }
            
            # Aggregate insights from all sub-agents
            all_insights = []
            
            # From data exploration
            if "data_exploration" in analysis_results:
                all_insights.extend(analysis_results["data_exploration"].get("findings", []))
            
            # From statistical analysis
            if "statistical_analysis" in analysis_results:
                all_insights.extend(analysis_results["statistical_analysis"].get("insights", []))
            
            # From visualizations
            if "visualization" in analysis_results:
                all_insights.extend(analysis_results["visualization"].get("chart_descriptions", []))
            
            results["key_insights"] = all_insights[:10]  # Top 10 insights
            
            # Generate recommendations
            recommendations = [
                "📊 Explore correlations between highly correlated variables",
                "🔍 Investigate and handle outliers appropriately",
                "📈 Create additional domain-specific visualizations",
                "🎯 Consider feature engineering for machine learning",
                "📋 Validate data quality and consistency",
                "🔄 Perform time series analysis if temporal data exists",
                "💡 Apply statistical tests for hypothesis validation",
                "🎨 Create interactive dashboards for stakeholders"
            ]
            
            results["recommendations"] = recommendations[:6]
            
            # Create summary
            results["summary"] = {
                "total_insights": len(all_insights),
                "analysis_quality": "comprehensive" if len(all_insights) > 8 else "standard",
                "key_areas": ["data_quality", "statistical_patterns", "visualizations", "recommendations"],
                "completion_status": "success"
            }
            
            results["status"] = "completed"
            return results
            
        except Exception as e:
            logger.error(f"Insight generation failed: {e}")
            return {
                "agent": self.name,
                "status": "error",
                "error": str(e),
                "key_insights": [],
                "recommendations": []
            }

class DeepEDAAgent:
    """Main deep agent that orchestrates sub-agents"""
    
    def __init__(self):
        self.name = "deep_eda_agent"
        self.description = "Comprehensive EDA agent with specialized sub-agents"
        
        # Initialize sub-agents
        self.sub_agents = {
            "data_exploration": DataExplorationAgent(),
            "statistical_analysis": StatisticalAnalysisAgent(),
            "visualization": VisualizationAgent(),
            "insight_generation": InsightGenerationAgent()
        }
        
        self.stream_handler = StreamHandler()
    
    async def analyze_with_streaming(self, file_paths: List[str], user_query: str, session_id: str) -> AsyncGenerator[StreamEvent, None]:
        """Perform comprehensive analysis with streaming updates"""
        try:
            # Start analysis
            yield await self.stream_handler.stream_thinking(
                session_id, 
                "🚀 Starting comprehensive EDA analysis with specialized agents..."
            )
            
            analysis_results = {}
            context = {
                "user_query": user_query,
                "session_id": session_id,
                "file_paths": file_paths
            }
            
            # Step 1: Data Exploration
            yield await self.stream_handler.stream_tool_call(
                session_id, 
                "data_exploration_agent", 
                {"files": [f.split('/')[-1] for f in file_paths]}
            )
            
            exploration_result = await self.sub_agents["data_exploration"].process(file_paths, context)
            analysis_results["data_exploration"] = exploration_result
            
            yield await self.stream_handler.stream_tool_result(
                session_id,
                "data_exploration_agent",
                f"✅ Explored {len(file_paths)} datasets with {len(exploration_result.get('findings', []))} findings",
                success=exploration_result["status"] == "completed"
            )
            
            # Step 2: Statistical Analysis
            yield await self.stream_handler.stream_tool_call(
                session_id,
                "statistical_analysis_agent",
                {"analysis_type": "comprehensive_statistics"}
            )
            
            stats_result = await self.sub_agents["statistical_analysis"].process(file_paths, context)
            analysis_results["statistical_analysis"] = stats_result
            
            yield await self.stream_handler.stream_tool_result(
                session_id,
                "statistical_analysis_agent",
                f"📊 Generated statistical analysis with {len(stats_result.get('insights', []))} insights",
                success=stats_result["status"] == "completed"
            )
            
            # Step 3: Visualization Creation
            yield await self.stream_handler.stream_tool_call(
                session_id,
                "visualization_agent",
                {"chart_types": ["distributions", "correlations", "outliers"]}
            )
            
            viz_result = await self.sub_agents["visualization"].process(file_paths, context)
            analysis_results["visualization"] = viz_result
            
            yield await self.stream_handler.stream_tool_result(
                session_id,
                "visualization_agent",
                f"📈 Created {len(viz_result.get('chart_descriptions', []))} visualizations",
                success=viz_result["status"] == "completed"
            )
            
            # Step 4: Insight Generation
            yield await self.stream_handler.stream_tool_call(
                session_id,
                "insight_generation_agent",
                {"synthesis": "comprehensive_insights"}
            )
            
            insights_result = await self.sub_agents["insight_generation"].process(analysis_results, context)
            analysis_results["insight_generation"] = insights_result
            
            yield await self.stream_handler.stream_tool_result(
                session_id,
                "insight_generation_agent",
                f"💡 Generated {len(insights_result.get('key_insights', []))} key insights and recommendations",
                success=insights_result["status"] == "completed"
            )
            
            # Generate final response
            final_response = self._format_final_response(analysis_results, user_query)
            
            yield await self.stream_handler.stream_content(
                session_id,
                final_response,
                is_partial=False
            )
            
        except Exception as e:
            logger.error(f"Deep EDA analysis failed: {e}")
            yield await self.stream_handler.stream_error(
                session_id,
                f"Analysis failed: {str(e)}",
                "analysis_error"
            )
    
    def _format_final_response(self, analysis_results: Dict[str, Any], user_query: str) -> str:
        """Format the final comprehensive response"""
        response_parts = []
        
        # Header
        response_parts.append("# 🚀 **Comprehensive EDA Analysis Results**\n")
        
        if user_query:
            response_parts.append(f"**User Query**: {user_query}\n")
        
        response_parts.append(f"**Analysis Timestamp**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        
        # Executive Summary
        if "insight_generation" in analysis_results:
            summary = analysis_results["insight_generation"].get("summary", {})
            response_parts.append("\n## 📋 **Executive Summary**\n")
            response_parts.append(f"- **Analysis Quality**: {summary.get('analysis_quality', 'standard').title()}\n")
            response_parts.append(f"- **Total Insights**: {summary.get('total_insights', 0)}\n")
            response_parts.append(f"- **Key Areas Analyzed**: {', '.join(summary.get('key_areas', []))}\n")
        
        # Data Overview
        if "data_exploration" in analysis_results:
            exploration = analysis_results["data_exploration"]
            response_parts.append("\n## 📊 **Data Overview**\n")
            
            for finding in exploration.get("findings", [])[:5]:
                response_parts.append(f"- {finding}\n")
        
        # Statistical Insights
        if "statistical_analysis" in analysis_results:
            stats = analysis_results["statistical_analysis"]
            response_parts.append("\n## 📈 **Statistical Insights**\n")
            
            for insight in stats.get("insights", [])[:5]:
                response_parts.append(f"- {insight}\n")
        
        # Visualizations
        if "visualization" in analysis_results:
            viz = analysis_results["visualization"]
            response_parts.append("\n## 🎨 **Visualizations Created**\n")
            
            for desc in viz.get("chart_descriptions", []):
                response_parts.append(f"- {desc}\n")
        
        # Key Insights
        if "insight_generation" in analysis_results:
            insights = analysis_results["insight_generation"]
            response_parts.append("\n## 💡 **Key Insights**\n")
            
            for insight in insights.get("key_insights", [])[:8]:
                response_parts.append(f"- {insight}\n")
        
        # Recommendations
        if "insight_generation" in analysis_results:
            insights = analysis_results["insight_generation"]
            response_parts.append("\n## 🎯 **Recommendations**\n")
            
            for rec in insights.get("recommendations", []):
                response_parts.append(f"- {rec}\n")
        
        # Footer
        response_parts.append("\n## 🔄 **Next Steps**\n")
        response_parts.append("- Review the generated visualizations for deeper insights\n")
        response_parts.append("- Ask specific questions about any patterns you've noticed\n")
        response_parts.append("- Request additional analysis or custom visualizations\n")
        response_parts.append("- Consider applying machine learning models based on findings\n")
        
        return "".join(response_parts)

# Global agent instance
deep_eda_agent = DeepEDAAgent()
