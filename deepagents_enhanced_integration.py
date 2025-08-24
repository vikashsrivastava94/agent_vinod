#!/usr/bin/env python3
"""
Integration script for DeepAgents Framework with Enhanced Tool Tracing
Demonstrates how to integrate the enhanced business analysis agent with the deepagents framework.
"""

import sys
import os
sys.path.append('/home/ec2-user/vikash/agent_vinod/deepagents-framework')

from core.tools import execute_code, register_file
from core.state import DeepAgentState
from enhanced_business_analysis_agent import EnhancedBusinessAnalysisAgent, ToolTracker
from databricks_integration import create_databricks_client
from typing import Dict, Any, List
import json

class DeepAgentsEnhancedWrapper:
    """Wrapper to integrate enhanced business analysis with deepagents framework."""
    
    def __init__(self):
        self.enhanced_agent = None
        self.databricks_client = None
        self.state = DeepAgentState()
        self.tool_tracker = ToolTracker()
        
    def initialize(self):
        """Initialize the enhanced agent and databricks client."""
        try:
            # Initialize Databricks client
            self.databricks_client = create_databricks_client()
            
            if self.databricks_client:
                # Initialize enhanced agent
                self.enhanced_agent = EnhancedBusinessAnalysisAgent(
                    databricks_client=self.databricks_client
                )
                
                # Add callback for tool tracing
                self.enhanced_agent.add_tool_callback(self._tool_callback)
                
                print("✅ Enhanced DeepAgents integration initialized successfully")
                return True
            else:
                print("❌ Failed to initialize Databricks client")
                return False
                
        except Exception as e:
            print(f"❌ Initialization error: {str(e)}")
            return False
    
    def _tool_callback(self, event_type: str, trace):
        """Handle tool execution events."""
        if event_type == "tool_started":
            print(f"🔧 Tool Started: {trace.tool_name} - {trace.purpose}")
        elif event_type == "tool_completed":
            status_icon = "✅" if trace.status == "success" else "❌"
            print(f"{status_icon} Tool Completed: {trace.tool_name} ({trace.execution_time:.2f}s)")
            if trace.error:
                print(f"   Error: {trace.error}")
    
    def execute_code_with_tracing(self, code: str, purpose: str, cluster_id: str = None, 
                                 is_final: bool = False) -> Dict[str, Any]:
        """Execute code with enhanced tracing."""
        
        if not self.enhanced_agent:
            return {"status": "error", "message": "Enhanced agent not initialized"}
        
        # Use the enhanced agent's execute_code_with_trace method
        result = self.enhanced_agent.execute_code_with_trace(
            code, purpose, cluster_id, is_final
        )
        
        return result
    
    def analyze_business_data(self, files_metadata: Dict[str, Any], 
                            business_context: str, cluster_id: str = None) -> Dict[str, Any]:
        """Perform comprehensive business analysis with tool tracing."""
        
        if not self.enhanced_agent:
            return {"status": "error", "message": "Enhanced agent not initialized"}
        
        print("🚀 Starting enhanced business analysis...")
        
        # Generate comprehensive analysis
        analysis_result = self.enhanced_agent.generate_comprehensive_analysis(
            files_metadata, business_context, cluster_id
        )
        
        # Get tool execution summary
        tool_summary = self.enhanced_agent.get_tool_execution_summary()
        
        print(f"📊 Analysis completed with {tool_summary['total_tools']} tool executions")
        print(f"   Success rate: {tool_summary['success_rate']:.1f}%")
        print(f"   Total time: {tool_summary['total_execution_time']:.2f}s")
        
        return {
            "analysis_result": analysis_result,
            "tool_summary": tool_summary,
            "intermediate_code": self.enhanced_agent.get_intermediate_code_history(),
            "final_code": self.enhanced_agent.get_final_code_blocks()
        }
    
    def create_notebook_with_final_code(self, analysis_result: Dict[str, Any], 
                                      files_metadata: Dict[str, Any], 
                                      notebook_name: str) -> str:
        """Create a Databricks notebook with only final, polished code."""
        
        if not self.enhanced_agent:
            return "# Error: Enhanced agent not initialized"
        
        print("📝 Creating consolidated notebook with final code only...")
        
        notebook_content = self.enhanced_agent.create_consolidated_notebook(
            analysis_result, files_metadata, notebook_name
        )
        
        print(f"✅ Notebook created: {len(notebook_content)} characters")
        
        return notebook_content
    
    def get_tool_execution_trace(self) -> List[Dict[str, Any]]:
        """Get detailed tool execution trace."""
        
        if not self.enhanced_agent:
            return []
        
        return self.enhanced_agent.get_tool_traces()
    
    def demonstrate_tool_separation(self, sample_data_path: str, cluster_id: str = None):
        """Demonstrate the separation between intermediate and final code execution."""
        
        print("🧪 Demonstrating tool execution separation...")
        
        # Example intermediate code (exploratory)
        intermediate_code = f"""
# Exploratory data analysis
df = spark.read.csv("{sample_data_path}", header=True, inferSchema=True)
print(f"Dataset shape: {{df.count()}} rows")
df.show(5)
df.describe().show()
"""
        
        # Execute as intermediate (won't go to final notebook)
        result1 = self.execute_code_with_tracing(
            intermediate_code, 
            "Exploratory data analysis", 
            cluster_id, 
            is_final=False
        )
        
        # Example final code (polished for notebook)
        final_code = f"""
# Load and prepare data for analysis
business_df = spark.read.csv("{sample_data_path}", header=True, inferSchema=True)

# Calculate key business metrics
metrics = business_df.agg(
    F.count("*").alias("total_records"),
    F.countDistinct("customer_id").alias("unique_customers") if "customer_id" in business_df.columns else F.lit(0).alias("unique_customers")
).collect()[0]

print(f"Business Metrics:")
print(f"Total Records: {{metrics['total_records']:,}}")
print(f"Unique Customers: {{metrics['unique_customers']:,}}")

display(business_df.limit(10))
"""
        
        # Execute as final (will go to notebook)
        result2 = self.execute_code_with_tracing(
            final_code, 
            "Calculate key business metrics", 
            cluster_id, 
            is_final=True
        )
        
        print(f"📊 Intermediate executions: {len(self.enhanced_agent.get_intermediate_code_history())}")
        print(f"📋 Final code blocks: {len(self.enhanced_agent.get_final_code_blocks())}")
        
        return {
            "intermediate_result": result1,
            "final_result": result2
        }

def main():
    """Demonstration of enhanced DeepAgents integration."""
    
    print("🔍 Enhanced DeepAgents Framework Integration Demo")
    print("=" * 50)
    
    # Initialize wrapper
    wrapper = DeepAgentsEnhancedWrapper()
    
    if not wrapper.initialize():
        print("❌ Failed to initialize. Please check your Databricks configuration.")
        return
    
    # Example file metadata (simulated)
    sample_files_metadata = {
        "sales_data.csv": {
            "filename": "sales_data.csv",
            "file_type": "csv",
            "dbfs_path": "/FileStore/shared_uploads/agent_data/sales_data.csv",
            "shape": [1000, 8],
            "columns": ["date", "customer_id", "product", "amount", "quantity", "region", "sales_rep", "category"],
            "numeric_columns": ["amount", "quantity"],
            "categorical_columns": ["product", "region", "sales_rep", "category"],
            "sample_data": [
                {"date": "2024-01-01", "customer_id": "C001", "product": "Widget A", "amount": 150.0},
                {"date": "2024-01-02", "customer_id": "C002", "product": "Widget B", "amount": 200.0}
            ]
        }
    }
    
    # Business context
    business_context = """
    We need to analyze our sales performance for Q4 2024. Key objectives:
    1. Identify top-performing products and regions
    2. Analyze customer behavior patterns
    3. Forecast sales for Q1 2025
    4. Recommend strategies for growth
    
    Please provide actionable insights for the sales team.
    """
    
    # Get available clusters
    clusters = wrapper.databricks_client.list_clusters()
    cluster_id = None
    
    if clusters:
        running_clusters = [c for c in clusters if c.get('state') == 'RUNNING']
        if running_clusters:
            cluster_id = running_clusters[0]['cluster_id']
            print(f"📊 Using cluster: {running_clusters[0]['cluster_name']}")
    
    # Demonstrate tool separation
    print("\n🧪 Demonstrating intermediate vs final code separation...")
    if cluster_id:
        wrapper.demonstrate_tool_separation(
            sample_files_metadata["sales_data.csv"]["dbfs_path"], 
            cluster_id
        )
    
    # Perform business analysis
    print("\n🚀 Performing comprehensive business analysis...")
    analysis_results = wrapper.analyze_business_data(
        sample_files_metadata, 
        business_context, 
        cluster_id
    )
    
    # Create notebook
    print("\n📝 Creating consolidated notebook...")
    notebook_content = wrapper.create_notebook_with_final_code(
        analysis_results["analysis_result"],
        sample_files_metadata,
        "Enhanced_Sales_Analysis_Demo"
    )
    
    # Display results
    print("\n📊 Analysis Results Summary:")
    print(f"   Domain: {analysis_results['analysis_result'].get('domain', 'unknown')}")
    print(f"   Tool executions: {analysis_results['tool_summary']['total_tools']}")
    print(f"   Success rate: {analysis_results['tool_summary']['success_rate']:.1f}%")
    print(f"   Intermediate code blocks: {len(analysis_results['intermediate_code'])}")
    print(f"   Final code blocks: {len(analysis_results['final_code'])}")
    
    # Show tool trace
    print("\n🔍 Tool Execution Trace:")
    traces = wrapper.get_tool_execution_trace()
    for trace in traces[-5:]:  # Show last 5 traces
        status_icon = {"success": "✅", "error": "❌", "running": "⏳"}.get(trace['status'], "🔧")
        print(f"   {status_icon} {trace['tool_name']}: {trace['purpose']}")
        if trace.get('execution_time'):
            print(f"      Time: {trace['execution_time']:.2f}s")
    
    print("\n✅ Enhanced DeepAgents integration demo completed!")
    print("\nKey Features Demonstrated:")
    print("1. ✅ Real-time tool execution tracing")
    print("2. ✅ Separation of intermediate vs final code")
    print("3. ✅ Consolidated notebook generation")
    print("4. ✅ Comprehensive business analysis")
    print("5. ✅ Integration with Databricks")

if __name__ == "__main__":
    main()
