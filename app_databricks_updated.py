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
