#!/usr/bin/env python3
"""
Enhanced Databricks Code Generation Agent with Notebook Links
Real integration with Databricks for code execution and analysis tracking.
"""

import streamlit as st
import pandas as pd
import json
import time
import tempfile
import os
from datetime import datetime
from typing import Dict, List, Any, Optional

# Import our modules
from bedrock_integration import invoke_model, check_aws_setup, BEDROCK_MODELS
from databricks_integration import (
    DatabricksClient, CodeExecutionTracker, 
    create_databricks_client, load_databricks_config, execution_tracker
)
from databricks_notebook_links import (
    create_execution_monitoring_section, create_notebook_links_section, 
    format_notebook_links_html
)

# Page configuration
st.set_page_config(
    page_title="Databricks AI Code Generator",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #ff6b35;
        text-align: center;
        margin-bottom: 2rem;
    }
    .status-success {
        background-color: #d4edda;
        border-left: 4px solid #28a745;
        padding: 1rem;
        border-radius: 0.375rem;
        margin: 1rem 0;
    }
    .status-error {
        background-color: #f8d7da;
        border-left: 4px solid #dc3545;
        padding: 1rem;
        border-radius: 0.375rem;
        margin: 1rem 0;
    }
    .status-warning {
        background-color: #fff3cd;
        border-left: 4px solid #ffc107;
        padding: 1rem;
        border-radius: 0.375rem;
        margin: 1rem 0;
    }
    .execution-metrics {
        background-color: #f8f9fa;
        border: 1px solid #dee2e6;
        border-radius: 0.375rem;
        padding: 1rem;
        margin: 1rem 0;
    }
    .code-execution-log {
        background-color: #1e1e1e;
        color: #ffffff;
        border-radius: 0.375rem;
        padding: 1rem;
        margin: 1rem 0;
        font-family: 'Courier New', monospace;
        max-height: 500px;
        overflow-y: auto;
        white-space: pre-wrap;
    }
    .databricks-links {
        background-color: #f0f2f6;
        border: 1px solid #dee2e6;
        border-radius: 0.375rem;
        padding: 1rem;
        margin: 1rem 0;
    }
    .databricks-links a {
        color: #0066cc;
        text-decoration: none;
        margin-right: 15px;
        display: inline-block;
        margin-bottom: 8px;
    }
    .databricks-links a:hover {
        text-decoration: underline;
    }
</style>
""", unsafe_allow_html=True)

def initialize_session_state():
    """Initialize session state variables."""
    if 'databricks_client' not in st.session_state:
        st.session_state.databricks_client = None
    if 'databricks_connected' not in st.session_state:
        st.session_state.databricks_connected = False
    if 'selected_cluster' not in st.session_state:
        st.session_state.selected_cluster = None
    if 'uploaded_files_metadata' not in st.session_state:
        st.session_state.uploaded_files_metadata = {}
    if 'generated_code_history' not in st.session_state:
        st.session_state.generated_code_history = []
    if 'execution_results' not in st.session_state:
        st.session_state.execution_results = []
    if 'databricks_config' not in st.session_state:
        st.session_state.databricks_config = {}

def setup_databricks_connection():
    """Setup Databricks connection."""
    config = load_databricks_config()
    
    if not config.get('workspace_url') or not config.get('access_token'):
        st.error("🔧 Databricks not configured. Please set up your configuration.")
        
        with st.expander("📋 Databricks Setup Instructions", expanded=True):
            st.markdown("""
            **To connect to Databricks:**
            
            1. **Get your workspace URL:**
               - Go to your Databricks workspace
               - Copy the URL (e.g., `https://your-workspace.databricks.com`)
            
            2. **Generate an access token:**
               - In Databricks, go to User Settings → Access Tokens
               - Generate a new token and copy it
            
            3. **Configure the connection:**
               - Set environment variables:
                 ```bash
                 export DATABRICKS_WORKSPACE_URL="https://your-workspace.databricks.com"
                 export DATABRICKS_ACCESS_TOKEN="your-token-here"
                 ```
               - Or create a `databricks_config.json` file with your credentials
            
            4. **Restart the application**
            """)
        return False
    
    # Store config in session state for link generation
    st.session_state.databricks_config = config
    
    if not st.session_state.databricks_client:
        try:
            client = create_databricks_client()
            if client:
                st.session_state.databricks_client = client
                st.session_state.databricks_connected = True
                return True
            else:
                st.error("❌ Failed to connect to Databricks. Check your credentials.")
                return False
        except Exception as e:
            st.error(f"❌ Databricks connection error: {str(e)}")
            return False
    
    return st.session_state.databricks_connected

def display_execution_result(result: Dict[str, Any]):
    """Display execution result with proper formatting and Databricks links."""
    
    # Get Databricks configuration for link generation
    config = st.session_state.get('databricks_config', {})
    workspace_url = config.get('workspace_url', '')
    cluster_id = st.session_state.get('selected_cluster', '')
    
    if result['status'] == 'success':
        st.markdown('<div class="status-success">✅ Code executed successfully!</div>', 
                   unsafe_allow_html=True)
        
        st.write(f"⏱️ **Execution Time:** {result.get('execution_time', 0):.2f} seconds")
        
        # Display Databricks monitoring links
        if workspace_url and cluster_id:
            st.markdown("### 🔗 Databricks Execution Links")
            
            monitoring_html = create_execution_monitoring_section(
                workspace_url, cluster_id, result
            )
            st.markdown(monitoring_html, unsafe_allow_html=True)
            
            # Additional quick links
            links = create_notebook_links_section(workspace_url, cluster_id, result)
            links_html = format_notebook_links_html(links)
            st.markdown(links_html, unsafe_allow_html=True)
        
        if 'results' in result and result['results']:
            results_data = result['results']
            
            # Display output
            if 'data' in results_data:
                st.markdown("### 📊 Execution Output")
                output_text = results_data['data'].get('text/plain', '')
                if output_text:
                    st.markdown(f'<div class="code-execution-log">{output_text}</div>', 
                               unsafe_allow_html=True)
            
            # Display any plots or visualizations
            if 'data' in results_data and 'image/png' in results_data['data']:
                st.markdown("### 📈 Generated Visualizations")
                import base64
                img_data = base64.b64decode(results_data['data']['image/png'])
                st.image(img_data)
    
    elif result['status'] == 'error':
        st.markdown('<div class="status-error">❌ Code execution failed!</div>', 
                   unsafe_allow_html=True)
        
        st.write(f"⏱️ **Execution Time:** {result.get('execution_time', 0):.2f} seconds")
        
        # Still show Databricks links for debugging
        if workspace_url and cluster_id:
            st.markdown("### 🔗 Debug in Databricks")
            
            debug_html = f"""
            <div style="background-color: #fff3cd; border-left: 4px solid #ffc107; padding: 15px; border-radius: 8px; margin: 10px 0;">
                <h4>🐛 Debug Execution</h4>
                <p>Check these Databricks links to debug the failed execution:</p>
                
                <div style="margin: 10px 0;">
                    <a href="{workspace_url.rstrip('/')}/#/setting/clusters/{cluster_id}/sparkUi" target="_blank">
                        🚀 Spark UI - Check job failures and error details
                    </a>
                </div>
                
                <div style="margin: 10px 0;">
                    <a href="{workspace_url.rstrip('/')}/#/setting/clusters/{cluster_id}/eventLogs" target="_blank">
                        📜 Cluster Logs - View detailed error logs
                    </a>
                </div>
                
                <div style="margin: 10px 0;">
                    <a href="{workspace_url.rstrip('/')}/#/notebook/create?clusterId={cluster_id}" target="_blank">
                        📓 Create Notebook - Test the code manually
                    </a>
                </div>
            </div>
            """
            st.markdown(debug_html, unsafe_allow_html=True)
        
        if 'error_details' in result:
            st.markdown("### 🐛 Error Details")
            error_text = str(result['error_details'])
            st.markdown(f'<div class="code-execution-log">{error_text}</div>', 
                       unsafe_allow_html=True)
    
    elif result['status'] == 'timeout':
        st.markdown('<div class="status-warning">⏰ Code execution timed out!</div>', 
                   unsafe_allow_html=True)
        st.write(result.get('message', 'Execution exceeded maximum time limit'))
        
        # Show links to check execution status
        if workspace_url and cluster_id:
            st.markdown("### 🔗 Check Execution Status")
            
            timeout_html = f"""
            <div style="background-color: #fff3cd; border-left: 4px solid #ffc107; padding: 15px; border-radius: 8px; margin: 10px 0;">
                <h4>⏰ Execution Timed Out</h4>
                <p>The execution may still be running. Check these links:</p>
                
                <div style="margin: 10px 0;">
                    <a href="{workspace_url.rstrip('/')}/#/setting/clusters/{cluster_id}/sparkUi" target="_blank">
                        🚀 Spark UI - Check if jobs are still running
                    </a>
                </div>
                
                <div style="margin: 10px 0;">
                    <a href="{workspace_url.rstrip('/')}/#/setting/clusters/{cluster_id}/eventLogs" target="_blank">
                        📜 Cluster Logs - View execution progress
                    </a>
                </div>
            </div>
            """
            st.markdown(timeout_html, unsafe_allow_html=True)
    
    else:
        st.markdown('<div class="status-warning">⚠️ Unknown execution status</div>', 
                   unsafe_allow_html=True)
        st.write(f"Status: {result['status']}")
        st.write(f"Message: {result.get('message', 'No message available')}")

# [Rest of the functions remain the same - analyze_file_for_code_generation, generate_databricks_code, etc.]
# I'll include the key ones here for completeness:

def analyze_file_for_code_generation(file, filename: str) -> Dict[str, Any]:
    """Analyze file structure for code generation context."""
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

def generate_databricks_code(analysis_request: str, files_metadata: Dict, model_name: str) -> str:
    """Generate PySpark code specifically for Databricks execution."""
    
    # Create detailed context about files
    files_context = []
    for filename, metadata in files_metadata.items():
        dbfs_path = metadata['dbfs_path']
        
        if metadata['file_type'] == 'csv':
            files_context.append(f"""
File: {filename} (uploaded to {dbfs_path})
- Shape: {metadata['shape'][0]} rows × {metadata['shape'][1]} columns
- Columns: {', '.join(metadata['columns'])}
- Numeric columns: {', '.join(metadata['numeric_columns'])}
- Categorical columns: {', '.join(metadata['categorical_columns'])}
- Data types: {metadata['dtypes']}
- Load with: spark.read.csv("{dbfs_path}", header=True, inferSchema=True)
""")
        elif metadata['file_type'] == 'txt':
            files_context.append(f"""
File: {filename} (uploaded to {dbfs_path})
- Size: {metadata['char_count']} characters, {metadata['word_count']} words
- Lines: {metadata['line_count']}
- Load with: spark.read.text("{dbfs_path}")
""")
    
    files_summary = "\n".join(files_context)
    
    system_prompt = f"""You are an expert PySpark developer for Databricks. Generate production-ready PySpark code that:

1. Uses Databricks-specific optimizations
2. Includes proper error handling and logging
3. Follows Databricks best practices
4. Uses display() for showing results in Databricks notebooks
5. Includes performance monitoring and execution tracking

Available files in DBFS:
{files_summary}

Code requirements:
- Start with necessary imports
- Load data from DBFS paths provided
- Include print statements for execution tracking
- Use display() to show DataFrames and plots
- Handle errors gracefully with try-catch blocks
- Add comments explaining each major step
- Include execution time tracking

Generate clean, executable PySpark code for Databricks environment."""

    prompt = f"""Generate PySpark code for Databricks to perform this analysis:

{analysis_request}

Requirements:
1. Load data from the DBFS paths provided in the context
2. Perform the requested analysis using PySpark operations
3. Include proper logging and error handling
4. Use display() to show results in Databricks
5. Track execution steps with print statements
6. Add performance monitoring

Return only the executable Python code, properly formatted and commented."""

    try:
        generated_code = invoke_model(
            model_name=model_name,
            prompt=prompt,
            temperature=0.1,
            max_tokens=4000,
            system_prompt=system_prompt
        )
        
        # Add execution tracking wrapper
        tracking_code = f"""
# Execution tracking and setup
import time
from datetime import datetime
from pyspark.sql import SparkSession

print(f"🚀 Starting analysis at {{datetime.now()}}")
execution_start_time = time.time()

try:
    # Initialize Spark session
    spark = SparkSession.builder.appName("AI_Generated_Analysis").getOrCreate()
    print("✅ Spark session initialized")
    
    # Generated analysis code
{generated_code}
    
    # Execution summary
    execution_time = time.time() - execution_start_time
    print(f"✅ Analysis completed successfully in {{execution_time:.2f}} seconds")
    
except Exception as e:
    execution_time = time.time() - execution_start_time
    print(f"❌ Analysis failed after {{execution_time:.2f}} seconds")
    print(f"Error: {{str(e)}}")
    raise e
"""
        
        return tracking_code if generated_code else "# Error: Could not generate code"
        
    except Exception as e:
        return f"# Error generating code: {str(e)}"

# [Continue with the rest of the main() function - it's quite long so I'll create it in the next step]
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

def execute_code_in_databricks(code: str, cluster_id: str, client: DatabricksClient) -> Dict[str, Any]:
    """Execute code in Databricks and return detailed results."""
    
    # Check cluster status first
    cluster_status = client.get_cluster_status(cluster_id)
    
    if cluster_status['status'] != 'success':
        return {
            'status': 'error',
            'message': f"Cluster not accessible: {cluster_status.get('message', 'Unknown error')}"
        }
    
    cluster_state = cluster_status.get('state', 'UNKNOWN')
    
    if cluster_state not in ['RUNNING']:
        if cluster_state in ['TERMINATED', 'TERMINATING']:
            st.warning("🔄 Cluster is not running. Starting cluster...")
            start_result = client.start_cluster(cluster_id)
            if start_result['status'] != 'success':
                return {
                    'status': 'error',
                    'message': f"Failed to start cluster: {start_result['message']}"
                }
            
            # Wait for cluster to start
            st.write("⏳ Waiting for cluster to start...")
            max_wait = 300  # 5 minutes
            wait_time = 0
            
            while wait_time < max_wait:
                time.sleep(10)
                wait_time += 10
                
                status = client.get_cluster_status(cluster_id)
                if status.get('state') == 'RUNNING':
                    st.success("✅ Cluster is now running!")
                    break
                elif status.get('state') in ['ERROR', 'UNKNOWN']:
                    return {
                        'status': 'error',
                        'message': f"Cluster failed to start: {status.get('state')}"
                    }
                
                st.write(f"⏳ Cluster state: {status.get('state', 'UNKNOWN')} (waited {wait_time}s)")
            
            if wait_time >= max_wait:
                return {
                    'status': 'timeout',
                    'message': 'Cluster failed to start within timeout period'
                }
    
    # Execute the code
    st.write("⚡ Executing code in Databricks...")
    execution_result = client.execute_code(cluster_id, code, 'python')
    
    # Log execution for tracking
    execution_tracker.log_execution(
        code=code,
        result=execution_result,
        metadata={
            'cluster_id': cluster_id,
            'timestamp': datetime.now(),
            'cluster_state': cluster_state
        }
    )
    
    return execution_result

def display_execution_analytics():
    """Display analytics about code execution patterns."""
    
    summary = execution_tracker.get_execution_summary()
    patterns = execution_tracker.get_code_patterns()
    
    if summary['total_executions'] > 0:
        st.markdown("### 📊 Execution Analytics")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Executions", summary['total_executions'])
        
        with col2:
            st.metric("Success Rate", f"{summary['success_rate']:.1f}%")
        
        with col3:
            st.metric("Avg Execution Time", f"{summary['average_execution_time']:.2f}s")
        
        with col4:
            st.metric("Total Runtime", f"{summary['total_execution_time']:.1f}s")
        
        if patterns:
            st.markdown("### 🔍 Code Pattern Analysis")
            
            pattern_df = pd.DataFrame([
                {'Pattern': pattern.replace('_', ' ').title(), 'Count': count}
                for pattern, count in patterns.items()
            ])
            
            st.bar_chart(pattern_df.set_index('Pattern'))

def main():
    """Main application function."""
    
    initialize_session_state()
    
    # Header
    st.markdown('<h1 class="main-header">🚀 Databricks AI Code Generator</h1>', 
                unsafe_allow_html=True)
    
    st.markdown("""
    **AI-Powered Code Generation with Real Databricks Execution**
    
    Generate PySpark code using LLM and execute it directly in your Databricks environment.
    Track execution patterns and understand how the AI agent analyzes your data.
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
            st.markdown('<div class="status-success">✅ Databricks Connected</div>', 
                       unsafe_allow_html=True)
            
            # Show workspace info
            config = st.session_state.get('databricks_config', {})
            if config.get('workspace_url'):
                workspace_url = config['workspace_url']
                st.markdown(f"**Workspace:** {workspace_url}")
                
                # Quick link to workspace
                st.markdown(f'<a href="{workspace_url}" target="_blank">🔗 Open Databricks Workspace</a>', 
                           unsafe_allow_html=True)
            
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
                    
                    # Show cluster status
                    cluster_id = st.session_state.selected_cluster
                    cluster_status = st.session_state.databricks_client.get_cluster_status(cluster_id)
                    if cluster_status['status'] == 'success':
                        state = cluster_status.get('state', 'UNKNOWN')
                        if state == 'RUNNING':
                            st.success(f"✅ Cluster is {state}")
                        else:
                            st.warning(f"⚠️ Cluster is {state}")
                else:
                    st.warning("No suitable clusters found")
            else:
                st.warning("No clusters available")
        else:
            st.markdown('<div class="status-error">❌ Databricks Not Connected</div>', 
                       unsafe_allow_html=True)
        
        # Model selection
        st.markdown("### 🤖 Code Generation Model")
        available_models = ["Claude 3.5 Sonnet", "Claude 3 Haiku", "Titan Text G1 - Express"]
        selected_model = st.selectbox(
            "Choose AI Model:",
            available_models,
            index=0
        )
        
        # Execution settings
        st.markdown("### ⚙️ Execution Settings")
        auto_upload = st.checkbox("Auto-upload files to DBFS", value=True)
        show_generated_code = st.checkbox("Show generated code", value=True)
        track_execution = st.checkbox("Track execution patterns", value=True)
    
    if not databricks_connected or not st.session_state.selected_cluster:
        st.warning("🔧 Please configure Databricks connection and select a cluster to continue.")
        return
    
    # Main content
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("## 📁 Data Upload & Analysis Request")
        
        # File upload
        uploaded_files = st.file_uploader(
            "Upload your data files:",
            type=['csv', 'txt', 'json'],
            accept_multiple_files=True,
            help="Files will be uploaded to Databricks DBFS for analysis"
        )
        
        # Process uploaded files
        if uploaded_files:
            files_metadata = {}
            
            with st.spinner("📋 Analyzing files..."):
                for file in uploaded_files:
                    metadata = analyze_file_for_code_generation(file, file.name)
                    files_metadata[file.name] = metadata
            
            st.session_state.uploaded_files_metadata = files_metadata
            
            # Display file metadata
            st.markdown("### 📊 File Analysis")
            for filename, metadata in files_metadata.items():
                with st.expander(f"📄 {filename}"):
                    if metadata['file_type'] == 'csv':
                        st.write(f"**Shape:** {metadata['shape'][0]} rows × {metadata['shape'][1]} columns")
                        st.write(f"**Columns:** {', '.join(metadata['columns'])}")
                        st.write(f"**DBFS Path:** `{metadata['dbfs_path']}`")
                    elif metadata['file_type'] == 'txt':
                        st.write(f"**Size:** {metadata['char_count']} characters")
                        st.write(f"**DBFS Path:** `{metadata['dbfs_path']}`")
            
            # Upload files to DBFS
            if auto_upload and st.button("📤 Upload Files to DBFS"):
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
        
        # Analysis request
        if st.session_state.uploaded_files_metadata:
            st.markdown("### 💭 Analysis Request")
            analysis_request = st.text_area(
                "What analysis would you like to perform?",
                placeholder="e.g., 'Create a correlation matrix and heatmap', 'Perform customer segmentation using clustering', 'Generate summary statistics and visualizations'",
                height=120
            )
            
            if st.button("🚀 Generate & Execute Code", type="primary"):
                if analysis_request.strip():
                    # Generate code
                    with st.spinner("🤖 Generating PySpark code..."):
                        generated_code = generate_databricks_code(
                            analysis_request,
                            st.session_state.uploaded_files_metadata,
                            selected_model
                        )
                    
                    # Store generated code
                    code_entry = {
                        'timestamp': datetime.now(),
                        'request': analysis_request,
                        'model': selected_model,
                        'code': generated_code,
                        'files': list(st.session_state.uploaded_files_metadata.keys())
                    }
                    st.session_state.generated_code_history.append(code_entry)
                    
                    # Execute code
                    execution_result = execute_code_in_databricks(
                        generated_code,
                        st.session_state.selected_cluster,
                        st.session_state.databricks_client
                    )
                    
                    st.session_state.execution_results.append({
                        'code_entry': code_entry,
                        'result': execution_result
                    })
                    
                    st.rerun()
                else:
                    st.warning("Please enter an analysis request.")
        else:
            st.info("👆 Upload files first to enable code generation.")
    
    with col2:
        st.markdown("## 🧮 Generated Code & Results")
        
        if st.session_state.execution_results:
            latest_execution = st.session_state.execution_results[-1]
            latest_code = latest_execution['code_entry']
            latest_result = latest_execution['result']
            
            st.markdown(f"**Request:** {latest_code['request']}")
            st.markdown(f"**Model:** {latest_code['model']}")
            st.markdown(f"**Generated at:** {latest_code['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}")
            
            if show_generated_code:
                st.markdown("### 🧮 Generated Code")
                st.code(latest_code['code'], language='python')
            
            st.markdown("### 📊 Execution Results")
            display_execution_result(latest_result)
        
        else:
            st.info("Generate and execute code to see results here.")
    
    # Analytics section
    if track_execution:
        display_execution_analytics()
    
    # Execution history
    if st.session_state.execution_results:
        st.markdown("## 📚 Execution History")
        
        with st.expander("View All Executions", expanded=False):
            for i, execution in enumerate(reversed(st.session_state.execution_results)):
                code_entry = execution['code_entry']
                result = execution['result']
                
                st.markdown(f"### Execution #{len(st.session_state.execution_results) - i}")
                st.markdown(f"**Request:** {code_entry['request']}")
                st.markdown(f"**Status:** {result['status']}")
                st.markdown(f"**Time:** {code_entry['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}")
                
                if result['status'] == 'success':
                    st.success(f"✅ Completed in {result.get('execution_time', 0):.2f}s")
                else:
                    st.error(f"❌ Failed: {result.get('message', 'Unknown error')}")
                
                st.markdown("---")
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666;">
    🚀 Databricks AI Code Generator | Powered by Amazon Bedrock & Databricks | DeepAgents Framework
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
