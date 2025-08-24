#!/usr/bin/env python3
"""
Simplified Data Analysis Tools without Heavy Dependencies
"""

import json
import csv
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
import statistics
from collections import Counter
import logging

logger = logging.getLogger(__name__)

class SimpleDataAnalysisTool:
    """Simplified data analysis tool using built-in Python libraries"""
    
    def __init__(self):
        self.name = "simple_data_analysis_tool"
        self.description = "Performs data analysis using built-in Python libraries"
        
    def load_csv_data(self, file_path: str) -> List[Dict[str, Any]]:
        """Load CSV data as list of dictionaries"""
        try:
            data = []
            with open(file_path, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    # Convert numeric strings to numbers where possible
                    converted_row = {}
                    for key, value in row.items():
                        try:
                            # Try to convert to float
                            if '.' in value:
                                converted_row[key] = float(value)
                            else:
                                converted_row[key] = int(value)
                        except (ValueError, TypeError):
                            # Keep as string if conversion fails
                            converted_row[key] = value
                    data.append(converted_row)
            return data
        except Exception as e:
            raise Exception(f"Error loading CSV from {file_path}: {str(e)}")
    
    def load_json_data(self, file_path: str) -> List[Dict[str, Any]]:
        """Load JSON data"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                data = json.load(file)
                if isinstance(data, list):
                    return data
                elif isinstance(data, dict):
                    return [data]
                else:
                    raise ValueError("JSON must contain a list or dictionary")
        except Exception as e:
            raise Exception(f"Error loading JSON from {file_path}: {str(e)}")
    
    def load_data(self, file_path: str) -> List[Dict[str, Any]]:
        """Load data from various file formats"""
        try:
            if file_path.endswith('.csv'):
                return self.load_csv_data(file_path)
            elif file_path.endswith('.json'):
                return self.load_json_data(file_path)
            else:
                raise ValueError(f"Unsupported file format: {file_path}")
        except Exception as e:
            raise Exception(f"Error loading data from {file_path}: {str(e)}")
    
    def get_basic_info(self, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Get basic information about the dataset"""
        if not data:
            return {"error": "No data available"}
        
        # Get column names from first row
        columns = list(data[0].keys()) if data else []
        
        # Analyze data types and missing values
        column_info = {}
        for col in columns:
            values = [row.get(col) for row in data]
            non_null_values = [v for v in values if v is not None and v != '']
            
            # Determine data type
            if non_null_values:
                sample_value = non_null_values[0]
                if isinstance(sample_value, (int, float)):
                    data_type = "numeric"
                else:
                    data_type = "text"
            else:
                data_type = "unknown"
            
            column_info[col] = {
                "type": data_type,
                "null_count": len(values) - len(non_null_values),
                "null_percentage": (len(values) - len(non_null_values)) / len(values) * 100 if values else 0
            }
        
        return {
            "row_count": len(data),
            "column_count": len(columns),
            "columns": columns,
            "column_info": column_info,
            "memory_usage_estimate": len(str(data)) / 1024  # Rough estimate in KB
        }
    
    def get_statistical_summary(self, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate statistical summary for numeric columns"""
        if not data:
            return {"error": "No data available"}
        
        columns = list(data[0].keys()) if data else []
        numeric_stats = {}
        categorical_stats = {}
        
        for col in columns:
            values = [row.get(col) for row in data if row.get(col) is not None]
            
            # Check if column is numeric
            numeric_values = []
            for val in values:
                if isinstance(val, (int, float)):
                    numeric_values.append(val)
                elif isinstance(val, str):
                    try:
                        numeric_values.append(float(val))
                    except ValueError:
                        pass
            
            if len(numeric_values) > 0:
                # Numeric statistics
                numeric_stats[col] = {
                    "count": len(numeric_values),
                    "mean": statistics.mean(numeric_values),
                    "median": statistics.median(numeric_values),
                    "min": min(numeric_values),
                    "max": max(numeric_values),
                    "std": statistics.stdev(numeric_values) if len(numeric_values) > 1 else 0
                }
                
                # Add quartiles if we have enough data
                if len(numeric_values) >= 4:
                    sorted_values = sorted(numeric_values)
                    n = len(sorted_values)
                    numeric_stats[col]["q1"] = sorted_values[n // 4]
                    numeric_stats[col]["q3"] = sorted_values[3 * n // 4]
            
            else:
                # Categorical statistics
                string_values = [str(val) for val in values if val is not None and val != '']
                if string_values:
                    value_counts = Counter(string_values)
                    categorical_stats[col] = {
                        "unique_count": len(value_counts),
                        "most_common": value_counts.most_common(5),
                        "total_count": len(string_values)
                    }
        
        return {
            "numeric_summary": numeric_stats,
            "categorical_summary": categorical_stats
        }
    
    def detect_outliers(self, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Detect outliers using IQR method"""
        if not data:
            return {"error": "No data available"}
        
        columns = list(data[0].keys()) if data else []
        outlier_info = {}
        
        for col in columns:
            values = [row.get(col) for row in data if row.get(col) is not None]
            
            # Get numeric values
            numeric_values = []
            for val in values:
                if isinstance(val, (int, float)):
                    numeric_values.append(val)
                elif isinstance(val, str):
                    try:
                        numeric_values.append(float(val))
                    except ValueError:
                        pass
            
            if len(numeric_values) >= 4:
                sorted_values = sorted(numeric_values)
                n = len(sorted_values)
                
                q1 = sorted_values[n // 4]
                q3 = sorted_values[3 * n // 4]
                iqr = q3 - q1
                
                lower_bound = q1 - 1.5 * iqr
                upper_bound = q3 + 1.5 * iqr
                
                outliers = [val for val in numeric_values if val < lower_bound or val > upper_bound]
                
                outlier_info[col] = {
                    "outlier_count": len(outliers),
                    "outlier_percentage": len(outliers) / len(numeric_values) * 100,
                    "lower_bound": lower_bound,
                    "upper_bound": upper_bound,
                    "outlier_values": outliers[:10]  # Show first 10 outliers
                }
        
        return outlier_info
    
    def generate_insights(self, data: List[Dict[str, Any]], basic_info: Dict[str, Any], stats: Dict[str, Any]) -> List[str]:
        """Generate data-driven insights"""
        insights = []
        
        if not data:
            return ["❌ No data available for analysis"]
        
        # Dataset size insights
        row_count = basic_info.get("row_count", 0)
        col_count = basic_info.get("column_count", 0)
        insights.append(f"📊 Dataset contains {row_count:,} rows and {col_count} columns")
        
        # Missing data insights
        column_info = basic_info.get("column_info", {})
        missing_cols = [col for col, info in column_info.items() if info.get("null_count", 0) > 0]
        
        if missing_cols:
            total_missing = sum(info.get("null_count", 0) for info in column_info.values())
            total_cells = row_count * col_count
            missing_pct = (total_missing / total_cells * 100) if total_cells > 0 else 0
            insights.append(f"🔍 {missing_pct:.1f}% of data is missing ({total_missing:,} values)")
        else:
            insights.append("✅ No missing values detected")
        
        # Data type insights
        numeric_cols = len(stats.get("numeric_summary", {}))
        categorical_cols = len(stats.get("categorical_summary", {}))
        insights.append(f"🔢 {numeric_cols} numeric columns, {categorical_cols} categorical columns")
        
        # Numeric insights
        numeric_summary = stats.get("numeric_summary", {})
        for col, col_stats in numeric_summary.items():
            mean_val = col_stats.get("mean", 0)
            std_val = col_stats.get("std", 0)
            if std_val > 0 and abs(std_val / mean_val) > 1:  # High coefficient of variation
                insights.append(f"📈 {col} shows high variability (CV: {std_val/mean_val:.2f})")
        
        # Categorical insights
        categorical_summary = stats.get("categorical_summary", {})
        for col, col_stats in categorical_summary.items():
            unique_count = col_stats.get("unique_count", 0)
            total_count = col_stats.get("total_count", 0)
            
            if unique_count == total_count and total_count > 1:
                insights.append(f"🆔 {col} appears to be a unique identifier")
            elif unique_count < 10:
                insights.append(f"📋 {col} has {unique_count} categories")
            elif unique_count / total_count < 0.1:
                insights.append(f"🎯 {col} has low cardinality ({unique_count} unique values)")
        
        return insights[:10]  # Limit to 10 insights
    
    def analyze(self, file_paths: List[str], user_query: str = "") -> Dict[str, Any]:
        """Perform comprehensive analysis on data files"""
        try:
            results = {
                "analysis_summary": {},
                "datasets": {},
                "insights": [],
                "recommendations": [],
                "timestamp": datetime.now().isoformat()
            }
            
            for file_path in file_paths:
                filename = file_path.split('/')[-1]
                
                try:
                    # Load data
                    data = self.load_data(file_path)
                    
                    # Basic info
                    basic_info = self.get_basic_info(data)
                    
                    # Statistical summary
                    stats = self.get_statistical_summary(data)
                    
                    # Outlier detection
                    outliers = self.detect_outliers(data)
                    
                    # Generate insights
                    insights = self.generate_insights(data, basic_info, stats)
                    
                    # Store results
                    results["datasets"][filename] = {
                        "basic_info": basic_info,
                        "statistical_summary": stats,
                        "outlier_analysis": outliers,
                        "sample_data": data[:5] if data else [],  # First 5 rows
                        "insights": insights
                    }
                    
                    results["insights"].extend(insights)
                    
                except Exception as e:
                    logger.error(f"Error analyzing {filename}: {e}")
                    results["datasets"][filename] = {
                        "error": str(e),
                        "insights": [f"❌ Failed to analyze {filename}: {str(e)}"]
                    }
            
            # Generate recommendations
            results["recommendations"] = self._generate_recommendations(results)
            
            # Create analysis summary
            results["analysis_summary"] = self._create_analysis_summary(results)
            
            return results
            
        except Exception as e:
            logger.error(f"Analysis failed: {str(e)}")
            raise Exception(f"Analysis failed: {str(e)}")
    
    def _generate_recommendations(self, results: Dict[str, Any]) -> List[str]:
        """Generate actionable recommendations"""
        recommendations = []
        
        for filename, dataset in results["datasets"].items():
            if "error" in dataset:
                continue
                
            basic_info = dataset.get("basic_info", {})
            column_info = basic_info.get("column_info", {})
            
            # Missing data recommendations
            missing_cols = [col for col, info in column_info.items() if info.get("null_count", 0) > 0]
            if missing_cols:
                recommendations.append(f"📋 Handle missing values in {filename}: {', '.join(missing_cols[:3])}")
            
            # Data type recommendations
            text_cols = [col for col, info in column_info.items() if info.get("type") == "text"]
            if text_cols:
                recommendations.append(f"🔄 Consider data type conversion for: {', '.join(text_cols[:2])}")
        
        # General recommendations
        recommendations.extend([
            "📊 Create visualizations to explore data patterns",
            "🔍 Investigate correlations between variables",
            "📈 Consider time series analysis if temporal data exists",
            "🎯 Apply statistical tests for hypothesis validation",
            "💡 Explore feature engineering opportunities"
        ])
        
        return recommendations[:8]  # Limit to 8 recommendations
    
    def _create_analysis_summary(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Create a high-level analysis summary"""
        total_datasets = len(results["datasets"])
        successful_analyses = len([d for d in results["datasets"].values() if "error" not in d])
        total_insights = len(results["insights"])
        
        summary = {
            "datasets_analyzed": total_datasets,
            "successful_analyses": successful_analyses,
            "insights_generated": total_insights,
            "analysis_quality": "comprehensive" if total_insights > 5 else "basic",
            "key_findings": results["insights"][:5],  # Top 5 insights
            "next_steps": results["recommendations"][:3]  # Top 3 recommendations
        }
        
        return summary

# Tool instance
simple_data_analysis_tool = SimpleDataAnalysisTool()
