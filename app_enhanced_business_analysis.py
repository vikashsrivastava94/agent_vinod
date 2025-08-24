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
from enhanced_business_analysis_agent import EnhancedBusinessAnalysisAgent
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
                
                # Initialize enhanced business analysis agent
                st.session_state.enhanced_agent = EnhancedBusinessAnalysisAgent(
                    databricks_client=client
                )
                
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
