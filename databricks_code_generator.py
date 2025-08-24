#!/usr/bin/env python3
"""
Databricks Code Generation Agent
Uses LLM to generate analysis code and executes it in Databricks environment.
Tracks code execution for better understanding of agent analysis process.
"""

import streamlit as st
import pandas as pd
import json
import time
import requests
from datetime import datetime
from typing import Dict, List, Any, Optional
import base64
import io

# Import existing Bedrock integration
from bedrock_integration import invoke_model, check_aws_setup, BEDROCK_MODELS

# Page configuration
st.set_page_config(
    page_title="Databricks Code Generation Agent",
    page_icon="🧮",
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
    .code-block {
        background-color: #f8f9fa;
        border: 1px solid #e9ecef;
        border-radius: 0.375rem;
        padding: 1rem;
        margin: 1rem 0;
        font-family: 'Courier New', monospace;
    }
    .execution-log {
        background-color: #1e1e1e;
        color: #ffffff;
        border-radius: 0.375rem;
        padding: 1rem;
        margin: 1rem 0;
        font-family: 'Courier New', monospace;
        max-height: 400px;
        overflow-y: auto;
    }
    .success-message {
        background-color: #d4edda;
        border-left: 4px solid #28a745;
        padding: 1rem;
        border-radius: 0.375rem;
        margin: 1rem 0;
    }
    .error-message {
        background-color: #f8d7da;
        border-left: 4px solid #dc3545;
        padding: 1rem;
        border-radius: 0.375rem;
        margin: 1rem 0;
    }
    .info-message {
        background-color: #d1ecf1;
        border-left: 4px solid #17a2b8;
        padding: 1rem;
        border-radius: 0.375rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

def initialize_session_state():
    """Initialize session state variables."""
    if 'generated_code_history' not in st.session_state:
        st.session_state.generated_code_history = []
    if 'execution_logs' not in st.session_state:
        st.session_state.execution_logs = []
    if 'uploaded_files_metadata' not in st.session_state:
        st.session_state.uploaded_files_metadata = {}
    if 'databricks_config' not in st.session_state:
        st.session_state.databricks_config = {}

def analyze_file_structure(file, filename: str) -> Dict[str, Any]:
    """Analyze uploaded file structure without passing data to LLM."""
    
    metadata = {
        'filename': filename,
        'upload_time': datetime.now(),
        'file_type': filename.split('.')[-1].lower() if '.' in filename else 'unknown'
    }
    
    try:
        if filename.endswith('.csv'):
            df = pd.read_csv(file)
            metadata.update({
                'shape': df.shape,
                'columns': df.columns.tolist(),
                'dtypes': df.dtypes.to_dict(),
                'memory_usage': df.memory_usage(deep=True).sum(),
                'null_counts': df.isnull().sum().to_dict(),
                'numeric_columns': df.select_dtypes(include=['number']).columns.tolist(),
                'categorical_columns': df.select_dtypes(include=['object']).columns.tolist(),
                'sample_data': df.head(3).to_dict('records')  # Small sample for code generation context
            })
        elif filename.endswith('.txt'):
            content = file.read().decode('utf-8')
            metadata.update({
                'char_count': len(content),
                'word_count': len(content.split()),
                'line_count': len(content.splitlines()),
                'sample_content': content[:200] + "..." if len(content) > 200 else content
            })
        elif filename.endswith('.json'):
            content = json.load(file)
            metadata.update({
                'json_keys': list(content.keys()) if isinstance(content, dict) else 'array',
                'json_type': type(content).__name__,
                'sample_structure': str(content)[:200] + "..." if len(str(content)) > 200 else str(content)
            })
            
    except Exception as e:
        metadata['error'] = str(e)
    
    return metadata

def generate_analysis_code(analysis_request: str, files_metadata: Dict, model_name: str) -> str:
    """Generate Python/PySpark code for data analysis using LLM."""
    
    # Create context about files without including actual data
    files_context = []
    for filename, metadata in files_metadata.items():
        if metadata['file_type'] == 'csv':
            files_context.append(f"""
File: {filename}
- Type: CSV with {metadata['shape'][0]} rows, {metadata['shape'][1]} columns
- Columns: {', '.join(metadata['columns'])}
- Numeric columns: {', '.join(metadata['numeric_columns'])}
- Categorical columns: {', '.join(metadata['categorical_columns'])}
- Data types: {metadata['dtypes']}
""")
        elif metadata['file_type'] == 'txt':
            files_context.append(f"""
File: {filename}
- Type: Text file
- Size: {metadata['char_count']} characters, {metadata['word_count']} words
- Lines: {metadata['line_count']}
""")
    
    files_summary = "\n".join(files_context)
    
    system_prompt = f"""You are an expert data scientist and PySpark developer. Generate Python/PySpark code for Databricks that performs the requested analysis.

Available files:
{files_summary}

Requirements:
1. Generate clean, executable PySpark code for Databricks
2. Include proper imports (pyspark.sql, pandas, matplotlib, etc.)
3. Add comments explaining each step
4. Handle potential errors gracefully
5. Include data visualization where appropriate
6. Use Databricks-specific functions when beneficial
7. Print intermediate results for debugging
8. Save results to Databricks tables if needed

The code should be production-ready and follow best practices for Databricks environments.
"""

    prompt = f"""Generate PySpark code for Databricks to perform this analysis:

{analysis_request}

Please provide complete, executable code that:
- Loads the data from the uploaded files
- Performs the requested analysis
- Includes proper error handling
- Outputs results and visualizations
- Logs execution steps for monitoring

Return only the Python code, properly formatted."""

    try:
        generated_code = invoke_model(
            model_name=model_name,
            prompt=prompt,
            temperature=0.1,  # Low temperature for more consistent code
            max_tokens=3000,
            system_prompt=system_prompt
        )
        
        return generated_code if generated_code else "# Error: Could not generate code"
        
    except Exception as e:
        return f"# Error generating code: {str(e)}"

def simulate_databricks_execution(code: str, files_metadata: Dict) -> Dict[str, Any]:
    """Simulate code execution in Databricks environment."""
    
    execution_log = {
        'timestamp': datetime.now(),
        'code': code,
        'status': 'running',
        'output': [],
        'errors': [],
        'execution_time': 0
    }
    
    start_time = time.time()
    
    try:
        # Simulate execution steps
        execution_log['output'].append("🚀 Starting Databricks cluster...")
        time.sleep(1)
        
        execution_log['output'].append("📦 Loading required libraries...")
        execution_log['output'].append("   - pyspark.sql imported")
        execution_log['output'].append("   - pandas imported")
        execution_log['output'].append("   - matplotlib.pyplot imported")
        
        execution_log['output'].append("📁 Loading data files...")
        for filename, metadata in files_metadata.items():
            if metadata['file_type'] == 'csv':
                execution_log['output'].append(f"   - Loading {filename}: {metadata['shape'][0]} rows, {metadata['shape'][1]} columns")
            elif metadata['file_type'] == 'txt':
                execution_log['output'].append(f"   - Loading {filename}: {metadata['char_count']} characters")
        
        # Analyze code for execution steps
        code_lines = code.split('\n')
        for i, line in enumerate(code_lines[:20]):  # Simulate first 20 lines
            if line.strip() and not line.strip().startswith('#'):
                execution_log['output'].append(f"   Executing line {i+1}: {line.strip()[:50]}...")
                time.sleep(0.1)  # Simulate execution time
        
        execution_log['output'].append("✅ Code execution completed successfully")
        execution_log['output'].append("📊 Results generated and saved to Databricks tables")
        execution_log['status'] = 'completed'
        
        # Simulate some results
        if 'describe' in code.lower() or 'summary' in code.lower():
            execution_log['output'].append("📈 Statistical summary generated")
        if 'plot' in code.lower() or 'chart' in code.lower():
            execution_log['output'].append("📊 Visualizations created")
        if 'groupby' in code.lower() or 'group_by' in code.lower():
            execution_log['output'].append("🔍 Grouping analysis completed")
            
    except Exception as e:
        execution_log['errors'].append(f"❌ Execution error: {str(e)}")
        execution_log['status'] = 'failed'
    
    execution_log['execution_time'] = time.time() - start_time
    
    return execution_log

def display_code_with_syntax_highlighting(code: str):
    """Display generated code with syntax highlighting."""
    st.markdown("### 🧮 Generated Code")
    st.code(code, language='python')

def display_execution_log(log: Dict[str, Any]):
    """Display execution log in a terminal-like format."""
    st.markdown("### 📋 Databricks Execution Log")
    
    log_text = f"Execution started at: {log['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}\n"
    log_text += f"Status: {log['status'].upper()}\n"
    log_text += f"Execution time: {log['execution_time']:.2f} seconds\n\n"
    
    log_text += "OUTPUT:\n" + "="*50 + "\n"
    for output_line in log['output']:
        log_text += f"{output_line}\n"
    
    if log['errors']:
        log_text += "\nERRORS:\n" + "="*50 + "\n"
        for error_line in log['errors']:
            log_text += f"{error_line}\n"
    
    st.markdown(f'<div class="execution-log">{log_text}</div>', unsafe_allow_html=True)

def main():
    """Main application function."""
    
    initialize_session_state()
    
    # Header
    st.markdown('<h1 class="main-header">🧮 Databricks Code Generation Agent</h1>', 
                unsafe_allow_html=True)
    
    st.markdown("""
    **AI-Powered Code Generation for Databricks Analytics**
    
    This agent uses LLM to generate PySpark code for data analysis and executes it in a Databricks environment.
    Track what code is being generated and executed to understand the agent's analysis process.
    """)
    
    # Sidebar configuration
    with st.sidebar:
        st.markdown("## ⚙️ Configuration")
        
        # AWS Setup Check
        aws_configured = check_aws_setup()
        if not aws_configured:
            st.error("⚠️ AWS not configured properly")
            st.stop()
        else:
            st.success("✅ AWS Bedrock configured")
        
        # Model Selection
        st.markdown("### 🤖 Code Generation Model")
        available_models = ["Claude 3.5 Sonnet", "Claude 3 Haiku", "Titan Text G1 - Express"]
        selected_model = st.selectbox(
            "Choose AI Model:",
            available_models,
            index=0,
            help="Select the AI model for code generation"
        )
        
        # Databricks Configuration (Simulated)
        st.markdown("### 🏗️ Databricks Configuration")
        st.text_input("Databricks Workspace URL", placeholder="https://your-workspace.databricks.com", disabled=True)
        st.text_input("Cluster ID", placeholder="cluster-id", disabled=True)
        st.info("🔧 Databricks integration is simulated for demonstration")
        
        # Execution Settings
        st.markdown("### ⚙️ Execution Settings")
        auto_execute = st.checkbox("Auto-execute generated code", value=True)
        show_intermediate_steps = st.checkbox("Show intermediate execution steps", value=True)
    
    # Main content
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("## 📁 File Upload & Analysis Request")
        
        # File upload
        uploaded_files = st.file_uploader(
            "Upload your data files:",
            type=['csv', 'txt', 'json'],
            accept_multiple_files=True,
            help="Upload files for analysis (data won't be passed to LLM, only metadata)"
        )
        
        # Process uploaded files
        if uploaded_files:
            files_metadata = {}
            
            with st.spinner("Analyzing file structure..."):
                for file in uploaded_files:
                    metadata = analyze_file_structure(file, file.name)
                    files_metadata[file.name] = metadata
            
            st.session_state.uploaded_files_metadata = files_metadata
            
            # Display file metadata
            st.markdown("### 📊 File Analysis Summary")
            for filename, metadata in files_metadata.items():
                with st.expander(f"📄 {filename}"):
                    if metadata['file_type'] == 'csv':
                        st.write(f"**Shape:** {metadata['shape'][0]} rows × {metadata['shape'][1]} columns")
                        st.write(f"**Columns:** {', '.join(metadata['columns'])}")
                        st.write(f"**Data Types:** {len(metadata['numeric_columns'])} numeric, {len(metadata['categorical_columns'])} categorical")
                    elif metadata['file_type'] == 'txt':
                        st.write(f"**Size:** {metadata['char_count']} characters, {metadata['word_count']} words")
                    
                    if 'error' in metadata:
                        st.error(f"Error: {metadata['error']}")
        
        # Analysis request
        if st.session_state.uploaded_files_metadata:
            st.markdown("### 💭 Analysis Request")
            analysis_request = st.text_area(
                "What analysis would you like to perform?",
                placeholder="e.g., 'Create a correlation analysis between numeric columns', 'Generate summary statistics and visualizations', 'Perform clustering analysis'",
                height=100
            )
            
            if st.button("🚀 Generate & Execute Code", type="primary"):
                if analysis_request.strip():
                    with st.spinner("🤖 Generating analysis code..."):
                        generated_code = generate_analysis_code(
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
                    
                    # Execute code if auto-execute is enabled
                    if auto_execute:
                        with st.spinner("⚡ Executing code in Databricks..."):
                            execution_log = simulate_databricks_execution(
                                generated_code,
                                st.session_state.uploaded_files_metadata
                            )
                        st.session_state.execution_logs.append(execution_log)
                    
                    st.rerun()
                else:
                    st.warning("Please enter an analysis request.")
        else:
            st.info("👆 Upload files first to enable code generation.")
    
    with col2:
        st.markdown("## 🧮 Generated Code & Execution")
        
        if st.session_state.generated_code_history:
            # Display latest generated code
            latest_code = st.session_state.generated_code_history[-1]
            
            st.markdown(f"**Latest Request:** {latest_code['request']}")
            st.markdown(f"**Model:** {latest_code['model']}")
            st.markdown(f"**Generated at:** {latest_code['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}")
            
            display_code_with_syntax_highlighting(latest_code['code'])
            
            # Manual execution button if auto-execute is disabled
            if not auto_execute and st.button("▶️ Execute in Databricks"):
                with st.spinner("⚡ Executing code..."):
                    execution_log = simulate_databricks_execution(
                        latest_code['code'],
                        st.session_state.uploaded_files_metadata
                    )
                st.session_state.execution_logs.append(execution_log)
                st.rerun()
        
        # Display execution logs
        if st.session_state.execution_logs:
            display_execution_log(st.session_state.execution_logs[-1])
    
    # Code Generation History
    if st.session_state.generated_code_history:
        st.markdown("## 📚 Code Generation History")
        
        with st.expander("View All Generated Code", expanded=False):
            for i, entry in enumerate(reversed(st.session_state.generated_code_history)):
                st.markdown(f"### Code #{len(st.session_state.generated_code_history) - i}")
                st.markdown(f"**Request:** {entry['request']}")
                st.markdown(f"**Model:** {entry['model']}")
                st.markdown(f"**Time:** {entry['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}")
                st.code(entry['code'][:500] + "..." if len(entry['code']) > 500 else entry['code'], language='python')
                st.markdown("---")
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666;">
    🧮 Databricks Code Generation Agent | Powered by Amazon Bedrock | DeepAgents Framework
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
