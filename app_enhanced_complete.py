#!/usr/bin/env python3
"""
Enhanced Business Analysis App with Real-Time Tool Tracing
Creates comprehensive business analysis with visible tool execution flow.
"""

import streamlit as st
import pandas as pd
import json
import time
import tempfile
import os
from datetime import datetime
from typing import Dict, List, Any, Optional
import threading
import queue

# Import our modules
from bedrock_integration import invoke_model, check_aws_setup, BEDROCK_MODELS
from databricks_integration import (
    DatabricksClient, CodeExecutionTracker, 
    create_databricks_client, load_databricks_config, execution_tracker
)
from restricted_adaptive_agent import RestrictedAdaptiveAgent
from databricks_notebook_manager import create_notebook_manager

# Page configuration
st.set_page_config(
    page_title="Enhanced Business Analysis with Tool Tracing",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for enhanced UI
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .tool-trace-container {
        background-color: #f8f9fa;
        border: 1px solid #dee2e6;
        border-radius: 0.5rem;
        padding: 1rem;
        margin: 1rem 0;
        max-height: 400px;
        overflow-y: auto;
    }
    .tool-trace-item {
        background-color: white;
        border-left: 4px solid #28a745;
        padding: 0.75rem;
        margin: 0.5rem 0;
        border-radius: 0.25rem;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    }
    .tool-trace-item.running {
        border-left-color: #ffc107;
        animation: pulse 2s infinite;
    }
    .tool-trace-item.error {
        border-left-color: #dc3545;
    }
    .tool-trace-item.success {
        border-left-color: #28a745;
    }
    @keyframes pulse {
        0% { opacity: 1; }
        50% { opacity: 0.7; }
        100% { opacity: 1; }
    }
    .business-insight {
        background-color: #e8f4fd;
        border-left: 4px solid #1f77b4;
        padding: 1rem;
        border-radius: 0.375rem;
        margin: 1rem 0;
    }
    .notebook-link {
        background-color: #d4edda;
        border: 2px solid #28a745;
        border-radius: 0.5rem;
        padding: 1.5rem;
        margin: 1rem 0;
        text-align: center;
    }
    .notebook-link a {
        color: #28a745;
        font-weight: bold;
        font-size: 1.2rem;
        text-decoration: none;
    }
    .notebook-link a:hover {
        text-decoration: underline;
    }
    .analysis-summary {
        background-color: #f8f9fa;
        border: 1px solid #dee2e6;
        border-radius: 0.375rem;
        padding: 1rem;
        margin: 1rem 0;
    }
    .domain-badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 1rem;
        font-size: 0.875rem;
        font-weight: bold;
        margin: 0.25rem;
    }
    .domain-ecommerce { background-color: #e3f2fd; color: #1565c0; }
    .domain-sales { background-color: #e8f5e8; color: #2e7d32; }
    .domain-customer { background-color: #fff3e0; color: #ef6c00; }
    .domain-financial { background-color: #fce4ec; color: #c2185b; }
    .domain-marketing { background-color: #f3e5f5; color: #7b1fa2; }
    .domain-general { background-color: #f5f5f5; color: #424242; }
    .execution-stats {
        background-color: #e7f3ff;
        border: 1px solid #b3d9ff;
        border-radius: 0.375rem;
        padding: 1rem;
        margin: 1rem 0;
    }
    .code-block {
        background-color: #f8f9fa;
        border: 1px solid #e9ecef;
        border-radius: 0.25rem;
        padding: 0.75rem;
        font-family: 'Courier New', monospace;
        font-size: 0.875rem;
        margin: 0.5rem 0;
        max-height: 200px;
        overflow-y: auto;
    }
</style>
""", unsafe_allow_html=True)

def initialize_session_state():
    """Initialize session state variables."""
    if 'databricks_client' not in st.session_state:
        st.session_state.databricks_client = None
    if 'notebook_manager' not in st.session_state:
        st.session_state.notebook_manager = None
    if 'enhanced_agent' not in st.session_state:
        st.session_state.enhanced_agent = None
    if 'databricks_connected' not in st.session_state:
        st.session_state.databricks_connected = False
    if 'selected_cluster' not in st.session_state:
        st.session_state.selected_cluster = None
    if 'uploaded_files_metadata' not in st.session_state:
        st.session_state.uploaded_files_metadata = {}
    if 'analysis_history' not in st.session_state:
        st.session_state.analysis_history = []
    if 'created_notebooks' not in st.session_state:
        st.session_state.created_notebooks = []
    if 'tool_traces' not in st.session_state:
        st.session_state.tool_traces = []
    if 'current_analysis_running' not in st.session_state:
        st.session_state.current_analysis_running = False
    if 'tool_trace_container' not in st.session_state:
        st.session_state.tool_trace_container = None

class StreamlitToolCallback:
    """Callback class to handle tool execution updates in Streamlit."""
    
    def __init__(self):
        self.trace_queue = queue.Queue()
    
    def __call__(self, event_type: str, trace):
        """Handle tool execution events."""
        try:
            # Add to session state
            if 'tool_traces' not in st.session_state:
                st.session_state.tool_traces = []
            
            if event_type == "tool_started":
                st.session_state.tool_traces.append({
                    'type': 'started',
                    'tool_name': trace.tool_name,
                    'purpose': trace.purpose,
                    'start_time': trace.start_time.strftime('%H:%M:%S'),
                    'status': 'running'
                })
            elif event_type == "tool_completed":
                # Update the last trace with completion info
                for trace_item in reversed(st.session_state.tool_traces):
                    if (trace_item['tool_name'] == trace.tool_name and 
                        trace_item['status'] == 'running'):
                        trace_item.update({
                            'status': trace.status,
                            'execution_time': trace.execution_time,
                            'end_time': trace.end_time.strftime('%H:%M:%S') if trace.end_time else None,
                            'error': trace.error
                        })
                        break
            
            # Trigger UI update
            self.trace_queue.put((event_type, trace))
            
        except Exception as e:
            # Don't let callback errors break the main flow
            pass

def setup_databricks_connection():
    """Setup Databricks connection and initialize enhanced agent."""
    config = load_databricks_config()
    
    if not config.get('workspace_url') or not config.get('access_token'):
        st.error("🔧 Databricks not configured. Please set up your configuration.")
        return False
    
    if not st.session_state.databricks_client:
        try:
            # Initialize Databricks client
            client = create_databricks_client()
            if client:
                st.session_state.databricks_client = client
                st.session_state.databricks_connected = True
                
                # Initialize notebook manager
                st.session_state.notebook_manager = create_notebook_manager(
                    config['workspace_url'], 
                    config['access_token']
                )
                
                # Initialize restricted adaptive analysis agent
                st.session_state.enhanced_agent = RestrictedAdaptiveAgent()
                
                # Add Streamlit callback for tool tracing
                callback = StreamlitToolCallback()
                st.session_state.enhanced_agent.add_tool_callback(callback)
                
                return True
            else:
                st.error("❌ Failed to connect to Databricks. Check your credentials.")
                return False
        except Exception as e:
            st.error(f"❌ Databricks connection error: {str(e)}")
            return False
    
    return st.session_state.databricks_connected

def display_tool_trace_panel():
    """Display real-time tool execution trace panel."""
    
    st.markdown("### 🔍 Tool Execution Trace")
    
    if not st.session_state.tool_traces:
        st.info("🔧 Tool executions will appear here during analysis...")
        return
    
    # Create container for tool traces
    trace_container = st.container()
    
    with trace_container:
        st.markdown('<div class="tool-trace-container">', unsafe_allow_html=True)
        
        for i, trace in enumerate(reversed(st.session_state.tool_traces[-10:])):  # Show last 10 traces
            status_class = trace['status']
            status_icon = {
                'running': '⏳',
                'success': '✅',
                'error': '❌'
            }.get(status_class, '🔧')
            
            execution_time_str = ""
            if trace.get('execution_time'):
                execution_time_str = f" ({trace['execution_time']:.2f}s)"
            
            error_info = ""
            if trace.get('error'):
                error_info = f"<br><small style='color: #dc3545;'>Error: {trace['error']}</small>"
            
            st.markdown(f"""
            <div class="tool-trace-item {status_class}">
                <strong>{status_icon} {trace['tool_name']}</strong>{execution_time_str}<br>
                <small>{trace['purpose']}</small>
                <br><small style='color: #6c757d;'>Started: {trace['start_time']}</small>
                {error_info}
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Auto-refresh during analysis
    if st.session_state.current_analysis_running:
        time.sleep(1)
        st.rerun()

def display_execution_statistics():
    """Display execution statistics and patterns."""
    
    if not st.session_state.enhanced_agent:
        return
    
    summary = st.session_state.enhanced_agent.get_tool_execution_summary()
    
    if summary['total_tools'] == 0:
        return
    
    st.markdown("### 📊 Execution Statistics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Tools", summary['total_tools'])
    
    with col2:
        st.metric("Success Rate", f"{summary['success_rate']:.1f}%")
    
    with col3:
        st.metric("Total Time", f"{summary['total_execution_time']:.2f}s")
    
    with col4:
        st.metric("Tools Used", len(summary['tools_used']))
    
    # Show tools used
    if summary['tools_used']:
        st.markdown("**Tools Used:** " + ", ".join(summary['tools_used']))

def analyze_file_for_business_analysis(file, filename: str) -> Dict[str, Any]:
    """Analyze file structure for business analysis context."""
    metadata = {
        'filename': filename,
        'upload_time': datetime.now(),
        'file_type': filename.split('.')[-1].lower() if '.' in filename else 'unknown',
        'dbfs_path': f"/FileStore/shared_uploads/agent_data/{filename}"
    }
    
    try:
        if filename.endswith('.csv'):
            df = pd.read_csv(file)
            metadata.update({
                'shape': df.shape,
                'columns': df.columns.tolist(),
                'dtypes': {col: str(dtype) for col, dtype in df.dtypes.items()},
                'memory_usage': int(df.memory_usage(deep=True).sum()),
                'null_counts': df.isnull().sum().to_dict(),
                'numeric_columns': df.select_dtypes(include=['number']).columns.tolist(),
                'categorical_columns': df.select_dtypes(include=['object']).columns.tolist(),
                'sample_data': df.head(3).to_dict('records')
            })
            
            # Save file temporarily for upload to DBFS
            with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as tmp_file:
                df.to_csv(tmp_file.name, index=False)
                metadata['temp_path'] = tmp_file.name
                
        elif filename.endswith('.txt'):
            content = file.read().decode('utf-8')
            metadata.update({
                'char_count': len(content),
                'word_count': len(content.split()),
                'line_count': len(content.splitlines()),
                'sample_content': content[:500] + "..." if len(content) > 500 else content
            })
            
            # Save file temporarily
            with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as tmp_file:
                tmp_file.write(content)
                metadata['temp_path'] = tmp_file.name
                
    except Exception as e:
        metadata['error'] = str(e)
    
    return metadata

def upload_files_to_databricks(files_metadata: Dict, client: DatabricksClient) -> Dict[str, Any]:
    """Upload files to Databricks DBFS."""
    upload_results = {}
    
    for filename, metadata in files_metadata.items():
        if 'temp_path' in metadata:
            st.write(f"📤 Uploading {filename} to DBFS...")
            
            result = client.upload_file_to_dbfs(
                metadata['temp_path'],
                metadata['dbfs_path']
            )
            
            upload_results[filename] = result
            
            # Clean up temporary file
            try:
                os.unlink(metadata['temp_path'])
            except:
                pass
    
    return upload_results

def display_business_domain_info(domain: str):
    """Display information about the detected business domain."""
    
    domain_info = {
        'ecommerce': {
            'icon': '🛒',
            'title': 'E-Commerce Analytics',
            'focus': 'Customer behavior, product performance, sales optimization'
        },
        'sales': {
            'icon': '💰',
            'title': 'Sales Analytics', 
            'focus': 'Pipeline analysis, revenue forecasting, territory performance'
        },
        'customer': {
            'icon': '👥',
            'title': 'Customer Analytics',
            'focus': 'Behavior patterns, churn prediction, satisfaction analysis'
        },
        'financial': {
            'icon': '📈',
            'title': 'Financial Analytics',
            'focus': 'Profitability, cost optimization, budget analysis'
        },
        'marketing': {
            'icon': '📢',
            'title': 'Marketing Analytics',
            'focus': 'Campaign performance, attribution, customer acquisition'
        },
        'general': {
            'icon': '📊',
            'title': 'General Analytics',
            'focus': 'Descriptive analytics, trends, correlations'
        }
    }
    
    info = domain_info.get(domain, domain_info['general'])
    
    st.markdown(f"""
    <div class="business-insight">
        <h4>{info['icon']} {info['title']}</h4>
        <p><strong>Analysis Focus:</strong> {info['focus']}</p>
        <span class="domain-badge domain-{domain}">{domain.upper()}</span>
    </div>
    """, unsafe_allow_html=True)
def create_and_execute_enhanced_analysis(files_metadata: Dict, business_context: str, 
                                       analysis_name: str, analysis_scope: str = "Auto-detect") -> Dict[str, Any]:
    """Create comprehensive business analysis with tool tracing."""
    
    st.session_state.current_analysis_running = True
    
    try:
        # Generate business analysis plan with adaptive scope
        scope_map = {
            "Auto-detect": None,
            "Simple": "simple", 
            "Standard": "standard",
            "Comprehensive": "comprehensive"
        }
        force_scope = scope_map.get(analysis_scope)
        
        with st.spinner("🧠 Analyzing request and generating appropriate analysis..."):
            analysis_plan = st.session_state.enhanced_agent.generate_adaptive_analysis(
                files_metadata, business_context, st.session_state.selected_cluster, force_scope
            )
        
        if 'error' in analysis_plan:
            return {'status': 'error', 'message': analysis_plan['error']}
        
        # Display detected domain
        domain = analysis_plan.get('domain', 'general')
        display_business_domain_info(domain)
        
        # Create notebook using restricted tools
        with st.spinner("📝 Creating notebook with restricted deepagents tools..."):
            notebook_content = st.session_state.enhanced_agent.create_analysis_notebook(
                analysis_plan, files_metadata, analysis_name
            )
        
        # Create notebook in Databricks
        with st.spinner("📤 Uploading notebook to Databricks workspace..."):
            notebook_result = st.session_state.notebook_manager.create_analysis_notebook(
                analysis_name, notebook_content, f"{domain}_analysis"
            )
        
        if notebook_result['status'] != 'success':
            return notebook_result
        
        # Execute notebook
        with st.spinner("⚡ Executing comprehensive analysis in Databricks..."):
            execution_result = st.session_state.notebook_manager.execute_notebook(
                notebook_result['notebook_path'],
                st.session_state.selected_cluster
            )
        
        # Combine results
        result = {
            'status': 'success',
            'domain': domain,
            'analysis_plan': analysis_plan,
            'notebook_result': notebook_result,
            'execution_result': execution_result,
            'timestamp': datetime.now(),
            'tool_summary': st.session_state.enhanced_agent.get_tool_execution_summary(),
            'intermediate_code_count': len(st.session_state.enhanced_agent.get_intermediate_code_history()),
            'final_code_count': len(st.session_state.enhanced_agent.get_final_code_blocks())
        }
        
        # Store in session state
        st.session_state.created_notebooks.append(result)
        
        return result
        
    finally:
        st.session_state.current_analysis_running = False

def display_enhanced_analysis_result(result: Dict[str, Any]):
    """Display the comprehensive analysis result with actual analysis summary."""
    
    if result['status'] == 'success':
        st.success("🎉 Enhanced Business Analysis Completed!")
        
        # Display actual analysis summary if available
        if 'analysis_summary' in result:
            analysis_summary = result['analysis_summary']
            
            st.markdown("### 📊 Analysis Summary")
            
            # Overview metrics
            overview = analysis_summary.get('overview', {})
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Domain", overview.get('domain', 'N/A'))
            with col2:
                st.metric("Data Sources", overview.get('data_sources', 0))
            with col3:
                st.metric("Total Records", f"{overview.get('total_records', 0):,}")
            with col4:
                st.metric("Analysis Scope", overview.get('scope', 'N/A'))
            
            # Key findings
            st.markdown("#### 🔍 Key Findings")
            key_findings = analysis_summary.get('key_findings', [])
            for finding in key_findings:
                st.write(f"• {finding}")
            
            # Analysis metrics
            st.markdown("#### 📈 Analysis Metrics")
            metrics = analysis_summary.get('metrics', {})
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Data Quality", metrics.get('data_quality', 'N/A'))
            with col2:
                st.metric("Completeness", metrics.get('completeness', 'N/A'))
            with col3:
                st.metric("Tools Used", metrics.get('tools_used', 0))
            
            # Visualizations and external data
            if analysis_summary.get('visualizations_created', 0) > 0:
                st.success(f"✅ Created {analysis_summary['visualizations_created']} visualizations")
            
            if analysis_summary.get('external_data_integrated', False):
                st.success("✅ External data integrated for enhanced insights")
            
            # Next steps
            st.markdown("#### 🎯 Recommended Next Steps")
            next_steps = analysis_summary.get('next_steps', [])
            for i, step in enumerate(next_steps, 1):
                st.write(f"{i}. {step}")
        
        # Display notebook link prominently
        notebook_url = result['notebook_result']['notebook_url']
        notebook_name = result['notebook_result']['notebook_name']
        
        st.markdown(f"""
        <div class="notebook-link">
            <h3>📊 Your Business Analysis Notebook</h3>
            <p><strong>Notebook:</strong> {notebook_name}</p>
            <p><strong>Location:</strong> /Workspace/Users/vikash.srivastava@nykaa.com/eda-hackathon</p>
            <a href="{notebook_url}" target="_blank">🚀 Open Analysis Notebook in Databricks</a>
        </div>
        """, unsafe_allow_html=True)
        
        # Display execution info
        if 'execution_result' in result and result['execution_result']['status'] == 'success':
            run_url = result['execution_result']['run_url']
            st.markdown(f"""
            <div class="analysis-summary">
                <h4>⚡ Execution Status</h4>
                <p>✅ Analysis is running in Databricks</p>
                <p><strong>Run ID:</strong> {result['execution_result']['run_id']}</p>
                <p><a href="{run_url}" target="_blank">📊 Monitor Execution Progress</a></p>
            </div>
            """, unsafe_allow_html=True)
        
        # Display tool execution summary
        if 'tool_summary' in result:
            tool_summary = result['tool_summary']
            st.markdown(f"""
            <div class="execution-stats">
                <h4>🔧 Tool Execution Summary</h4>
                <p><strong>Total Tools Used:</strong> {tool_summary['total_tools']}</p>
                <p><strong>Success Rate:</strong> {tool_summary['success_rate']:.1f}%</p>
                <p><strong>Total Execution Time:</strong> {tool_summary['total_execution_time']:.2f}s</p>
                <p><strong>Tools:</strong> {', '.join(tool_summary['tools_used'])}</p>
                <p><strong>Available Tools:</strong> {len(st.session_state.enhanced_agent.get_available_tools()) if st.session_state.enhanced_agent else 'N/A'}</p>
            </div>
            """, unsafe_allow_html=True)
        
        # Display analysis summary with scope information
        domain = result.get('domain', 'general')
        analysis_scope = result.get('analysis_scope', 'standard')
        scope_description = result.get('scope_description', 'Standard analysis')
        tools_limit = result.get('tools_limit', 'N/A')
        
        st.markdown(f"""
        <div class="analysis-summary">
            <h4>📋 Analysis Configuration</h4>
            <p><strong>Business Domain:</strong> <span class="domain-badge domain-{domain}">{domain.upper()}</span></p>
            <p><strong>Analysis Scope:</strong> {analysis_scope.title()} - {scope_description}</p>
            <p><strong>Tools Limit:</strong> {tools_limit} tool calls maximum</p>
            <p><strong>Framework:</strong> Extended Tools with Business Analysis Capabilities</p>
            <p><strong>Created:</strong> {result['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>
        """, unsafe_allow_html=True)
        
    else:
        st.error(f"❌ Analysis failed: {result.get('message', 'Unknown error')}")

def display_intermediate_code_history():
    """Display history of intermediate code executions."""
    
    if not st.session_state.enhanced_agent:
        return
    
    intermediate_history = st.session_state.enhanced_agent.get_intermediate_code_history()
    
    if not intermediate_history:
        st.info("🔍 Intermediate code executions will appear here during analysis...")
        return
    
    st.markdown("### 🧪 Intermediate Code Executions")
    st.markdown("*These are exploratory code blocks executed during analysis but not included in the final notebook.*")
    
    for i, code_block in enumerate(reversed(intermediate_history[-5:])):  # Show last 5
        with st.expander(f"🔬 {code_block['purpose']} - {code_block['timestamp'].strftime('%H:%M:%S')}"):
            st.markdown("**Purpose:**")
            st.write(code_block['purpose'])
            
            st.markdown("**Code:**")
            st.markdown(f'<div class="code-block">{code_block["code"]}</div>', unsafe_allow_html=True)
            
            st.markdown("**Result:**")
            if code_block['result']['status'] == 'success':
                st.success(f"✅ Executed successfully in {code_block['result'].get('execution_time', 0):.2f}s")
            else:
                st.error(f"❌ Execution failed: {code_block['result'].get('message', 'Unknown error')}")

def display_final_code_blocks():
    """Display final code blocks that will be in the notebook."""
    
    if not st.session_state.enhanced_agent:
        return
    
    final_blocks = st.session_state.enhanced_agent.get_final_code_blocks()
    
    if not final_blocks:
        st.info("📝 Final code blocks will appear here after analysis...")
        return
    
    st.markdown("### 📋 Final Code Blocks")
    st.markdown("*These are the polished code blocks included in the final Databricks notebook.*")
    
    for i, code_block in enumerate(final_blocks):
        with st.expander(f"📊 {code_block['purpose']} - Final Code"):
            st.markdown("**Purpose:**")
            st.write(code_block['purpose'])
            
            st.markdown("**Code:**")
            st.markdown(f'<div class="code-block">{code_block["code"]}</div>', unsafe_allow_html=True)
            
            st.markdown("**Status:**")
            if code_block['result']['status'] == 'success':
                st.success(f"✅ Ready for notebook inclusion")
            else:
                st.warning(f"⚠️ May need review: {code_block['result'].get('message', '')}")

def display_notebook_history():
    """Display history of created notebooks with enhanced details."""
    
    if st.session_state.created_notebooks:
        st.markdown("## 📚 Enhanced Analysis Notebook History")
        
        for i, result in enumerate(reversed(st.session_state.created_notebooks)):
            with st.expander(f"📊 Analysis #{len(st.session_state.created_notebooks) - i} - {result.get('domain', 'general').title()}"):
                
                notebook_url = result['notebook_result']['notebook_url']
                notebook_name = result['notebook_result']['notebook_name']
                
                # Basic info
                st.markdown(f"""
                **Notebook:** {notebook_name}  
                **Domain:** {result.get('domain', 'general').title()}  
                **Created:** {result['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}  
                **Status:** {'✅ Success' if result['status'] == 'success' else '❌ Failed'}
                
                [🚀 Open Notebook]({notebook_url})
                """)
                
                # Tool execution details
                if 'tool_summary' in result:
                    tool_summary = result['tool_summary']
                    st.markdown(f"""
                    **Tool Execution Summary:**
                    - Tools Used: {tool_summary['total_tools']} ({', '.join(tool_summary['tools_used'])})
                    - Success Rate: {tool_summary['success_rate']:.1f}%
                    - Execution Time: {tool_summary['total_execution_time']:.2f}s
                    - Intermediate Code: {result.get('intermediate_code_count', 0)} blocks
                    - Final Code: {result.get('final_code_count', 0)} blocks
                    """)

def main():
    """Main application function with enhanced tool tracing."""
    
    initialize_session_state()
    
    # Header
    st.markdown('<h1 class="main-header">🔧 Restricted Tools Adaptive Business Analysis</h1>', 
                unsafe_allow_html=True)
    
    st.markdown("""
    **Intelligent Business Analytics Using Only DeepAgents Framework Tools**
    
    This app uses a restricted set of tools from the deepagents framework for analysis:
    - `execute_code` - Execute Python analysis code
    - `think` - Plan and reason about analysis steps  
    - `get_data_dictionary` - Access data schema information
    - `write_file` - Save analysis results and notebooks
    - `read_file` - Read data and configuration files
    - Plus other core deepagents tools for file management
    
    The analysis automatically adapts scope based on your request complexity while using only these approved tools.
    
    **Analysis Scopes:**
    - 🔍 **Simple**: Quick answers using minimal tools (3 tool calls max)
    - 📊 **Standard**: Balanced analysis with moderate tool usage (6 tool calls max)  
    - 🎯 **Comprehensive**: Full analysis with all available tools (10 tool calls max)
    """)
    
    # Check AWS setup
    if not check_aws_setup():
        st.error("⚠️ AWS Bedrock not configured properly")
        st.stop()
    
    # Setup Databricks connection
    databricks_connected = setup_databricks_connection()
    
    # Sidebar configuration
    with st.sidebar:
        st.markdown("## ⚙️ Configuration")
        
        # Connection status
        if databricks_connected:
            st.success("✅ Databricks Connected")
            st.success("✅ Restricted Agent Initialized")
            st.info("📁 Notebooks will be saved to:\n`/Workspace/Users/vikash.srivastava@nykaa.com/eda-hackathon`")
            
            # Show available tools
            if st.session_state.enhanced_agent:
                available_tools = st.session_state.enhanced_agent.get_available_tools()
                with st.expander("🔧 Available DeepAgents Tools"):
                    for tool in available_tools:
                        st.write(f"• `{tool}`")
            
            # Cluster selection
            clusters = st.session_state.databricks_client.list_clusters()
            if clusters:
                cluster_options = {f"{c['cluster_name']} ({c['cluster_id']})": c['cluster_id'] 
                                 for c in clusters if c.get('state') in ['RUNNING', 'TERMINATED']}
                
                if cluster_options:
                    selected_cluster_display = st.selectbox(
                        "Select Databricks Cluster:",
                        list(cluster_options.keys())
                    )
                    st.session_state.selected_cluster = cluster_options[selected_cluster_display]
                else:
                    st.warning("No suitable clusters found")
            else:
                st.warning("No clusters available")
        else:
            st.error("❌ Databricks Not Connected")
            st.error("❌ Restricted Agent Not Available")
        
        # Analysis settings
        st.markdown("### 🎯 Enhanced Analysis Settings")
        analysis_scope = st.selectbox(
            "Analysis Scope:",
            ["Auto-detect", "Simple", "Standard", "Comprehensive"],
            index=0,
            help="Auto-detect will choose the appropriate scope based on your request"
        )
        
        analysis_depth = st.selectbox(
            "Analysis Depth:",
            ["Comprehensive", "Standard", "Quick"],
            index=0
        )
        
        include_predictions = st.checkbox("Include Predictive Analytics", value=True)
        include_visualizations = st.checkbox("Generate Visualizations", value=True)
        auto_execute = st.checkbox("Auto-execute Notebook", value=True)
        show_intermediate_code = st.checkbox("Show Intermediate Code", value=True)
        real_time_tracing = st.checkbox("Real-time Tool Tracing", value=True)
    
    if not databricks_connected or not st.session_state.selected_cluster:
        st.warning("🔧 Please configure Databricks connection and select a cluster to continue.")
        return
    
    # Main content with enhanced layout
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("## 📁 Business Data Upload")
        
        # File upload
        uploaded_files = st.file_uploader(
            "Upload your business data files:",
            type=['csv', 'txt', 'json'],
            accept_multiple_files=True,
            help="Upload data files for comprehensive business analysis with tool tracing"
        )
        
        # Process uploaded files
        if uploaded_files:
            files_metadata = {}
            
            with st.spinner("📋 Analyzing business data..."):
                for file in uploaded_files:
                    metadata = analyze_file_for_business_analysis(file, file.name)
                    files_metadata[file.name] = metadata
            
            st.session_state.uploaded_files_metadata = files_metadata
            
            # Display file metadata
            st.markdown("### 📊 Data Overview")
            for filename, metadata in files_metadata.items():
                with st.expander(f"📄 {filename}"):
                    if metadata['file_type'] == 'csv':
                        st.write(f"**Records:** {metadata['shape'][0]:,} rows × {metadata['shape'][1]} columns")
                        st.write(f"**Business Fields:** {', '.join(metadata['columns'])}")
                        st.write(f"**Key Metrics:** {len(metadata['numeric_columns'])} numeric, {len(metadata['categorical_columns'])} categorical")
            
            # Upload files to DBFS
            if st.button("📤 Upload Data to Databricks"):
                with st.spinner("📤 Uploading files to Databricks..."):
                    upload_results = upload_files_to_databricks(
                        files_metadata, 
                        st.session_state.databricks_client
                    )
                
                for filename, result in upload_results.items():
                    if result['status'] == 'success':
                        st.success(f"✅ {filename} uploaded successfully")
                    else:
                        st.error(f"❌ Failed to upload {filename}: {result['message']}")
        
        # Business analysis request
        if st.session_state.uploaded_files_metadata:
            st.markdown("### 🎯 Enhanced Business Analysis Request")
            
            analysis_name = st.text_input(
                "Analysis Name:",
                placeholder="e.g., Q4_Customer_Analysis_Enhanced, Sales_Performance_Review_v2",
                help="This will be used as the notebook name"
            )
            
            business_context = st.text_area(
                "Business Context & Objectives:",
                placeholder="e.g., 'We want to understand customer churn patterns and identify high-value segments for retention campaigns. Focus on revenue impact and actionable recommendations for the marketing team. Please show all intermediate analysis steps.'",
                height=120,
                help="Provide context about your business goals and what insights you're looking for"
            )
            
            if st.button("🚀 Generate Enhanced Business Analysis", type="primary"):
                if analysis_name.strip() and business_context.strip():
                    # Clear previous traces
                    st.session_state.tool_traces = []
                    
                    result = create_and_execute_enhanced_analysis(
                        st.session_state.uploaded_files_metadata,
                        business_context,
                        analysis_name,
                        analysis_scope
                    )
                    
                    st.session_state.current_analysis_result = result
                    st.rerun()
                else:
                    st.warning("Please provide both analysis name and business context.")
        else:
            st.info("👆 Upload business data files to start enhanced analysis.")
    
    with col2:
        st.markdown("## 📊 Enhanced Analysis Results")
        
        # Tool execution trace panel
        if real_time_tracing:
            display_tool_trace_panel()
        
        # Execution statistics
        display_execution_statistics()
        
        # Analysis results
        if hasattr(st.session_state, 'current_analysis_result'):
            display_enhanced_analysis_result(st.session_state.current_analysis_result)
        else:
            st.info("Generate enhanced business analysis to see results here.")
    
    # Additional panels for code visibility
    if show_intermediate_code:
        st.markdown("---")
        
        col3, col4 = st.columns([1, 1])
        
        with col3:
            display_intermediate_code_history()
        
        with col4:
            display_final_code_blocks()
    
    # Enhanced notebook history
    st.markdown("---")
    display_notebook_history()
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666;">
    🔍 Enhanced AI Business Analysis | Real-Time Tool Tracing | Powered by Amazon Bedrock & Databricks | DeepAgents Framework
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
