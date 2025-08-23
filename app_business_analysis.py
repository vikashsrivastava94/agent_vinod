#!/usr/bin/env python3
"""
Enhanced Business Analysis App with Databricks Notebook Integration
Creates comprehensive business analysis notebooks in Databricks workspace.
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
from business_analysis_agent import BusinessAnalysisAgent
from databricks_notebook_manager import create_notebook_manager

# Page configuration
st.set_page_config(
    page_title="Business Analysis with Databricks",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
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
</style>
""", unsafe_allow_html=True)

def initialize_session_state():
    """Initialize session state variables."""
    if 'databricks_client' not in st.session_state:
        st.session_state.databricks_client = None
    if 'notebook_manager' not in st.session_state:
        st.session_state.notebook_manager = None
    if 'business_agent' not in st.session_state:
        st.session_state.business_agent = None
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

def setup_databricks_connection():
    """Setup Databricks connection and initialize managers."""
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
                
                # Initialize business analysis agent
                st.session_state.business_agent = BusinessAnalysisAgent()
                
                return True
            else:
                st.error("❌ Failed to connect to Databricks. Check your credentials.")
                return False
        except Exception as e:
            st.error(f"❌ Databricks connection error: {str(e)}")
            return False
    
    return st.session_state.databricks_connected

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

def create_and_execute_business_analysis(files_metadata: Dict, business_context: str, 
                                       analysis_name: str) -> Dict[str, Any]:
    """Create comprehensive business analysis notebook and execute it."""
    
    # Generate business analysis plan
    with st.spinner("🧠 Generating comprehensive business analysis plan..."):
        analysis_plan = st.session_state.business_agent.generate_comprehensive_analysis(
            files_metadata, business_context
        )
    
    if 'error' in analysis_plan:
        return {'status': 'error', 'message': analysis_plan['error']}
    
    # Display detected domain
    domain = analysis_plan.get('domain', 'general')
    display_business_domain_info(domain)
    
    # Create consolidated notebook
    with st.spinner("📝 Creating consolidated Databricks notebook..."):
        notebook_content = st.session_state.business_agent.create_consolidated_notebook(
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
        'timestamp': datetime.now()
    }
    
    # Store in session state
    st.session_state.created_notebooks.append(result)
    
    return result

def display_analysis_result(result: Dict[str, Any]):
    """Display the comprehensive analysis result."""
    
    if result['status'] == 'success':
        st.success("🎉 Comprehensive Business Analysis Completed!")
        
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
        
        # Display analysis summary
        domain = result.get('domain', 'general')
        st.markdown(f"""
        <div class="analysis-summary">
            <h4>📋 Analysis Summary</h4>
            <p><strong>Business Domain:</strong> <span class="domain-badge domain-{domain}">{domain.upper()}</span></p>
            <p><strong>Analysis Type:</strong> Comprehensive Business Intelligence</p>
            <p><strong>Created:</strong> {result['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>
        """, unsafe_allow_html=True)
        
    else:
        st.error(f"❌ Analysis failed: {result.get('message', 'Unknown error')}")

def display_notebook_history():
    """Display history of created notebooks."""
    
    if st.session_state.created_notebooks:
        st.markdown("## 📚 Analysis Notebook History")
        
        for i, result in enumerate(reversed(st.session_state.created_notebooks)):
            with st.expander(f"📊 Analysis #{len(st.session_state.created_notebooks) - i} - {result.get('domain', 'general').title()}"):
                
                notebook_url = result['notebook_result']['notebook_url']
                notebook_name = result['notebook_result']['notebook_name']
                
                st.markdown(f"""
                **Notebook:** {notebook_name}  
                **Domain:** {result.get('domain', 'general').title()}  
                **Created:** {result['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}  
                **Status:** {'✅ Success' if result['status'] == 'success' else '❌ Failed'}
                
                [🚀 Open Notebook]({notebook_url})
                """)

def main():
    """Main application function."""
    
    initialize_session_state()
    
    # Header
    st.markdown('<h1 class="main-header">📊 AI Business Analysis with Databricks</h1>', 
                unsafe_allow_html=True)
    
    st.markdown("""
    **Comprehensive Business Intelligence & Analytics**
    
    Upload your business data and get in-depth analysis with actionable insights. 
    All analysis is performed in consolidated Databricks notebooks stored in your workspace.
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
            st.info("📁 Notebooks will be saved to:\n`/Workspace/Users/vikash.srivastava@nykaa.com/eda-hackathon`")
            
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
        
        # Analysis settings
        st.markdown("### 🎯 Analysis Settings")
        analysis_depth = st.selectbox(
            "Analysis Depth:",
            ["Comprehensive", "Standard", "Quick"],
            index=0
        )
        
        include_predictions = st.checkbox("Include Predictive Analytics", value=True)
        include_visualizations = st.checkbox("Generate Visualizations", value=True)
        auto_execute = st.checkbox("Auto-execute Notebook", value=True)
    
    if not databricks_connected or not st.session_state.selected_cluster:
        st.warning("🔧 Please configure Databricks connection and select a cluster to continue.")
        return
    
    # Main content
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("## 📁 Business Data Upload")
        
        # File upload
        uploaded_files = st.file_uploader(
            "Upload your business data files:",
            type=['csv', 'txt', 'json'],
            accept_multiple_files=True,
            help="Upload data files for comprehensive business analysis"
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
            st.markdown("### 🎯 Business Analysis Request")
            
            analysis_name = st.text_input(
                "Analysis Name:",
                placeholder="e.g., Q4_Customer_Analysis, Sales_Performance_Review",
                help="This will be used as the notebook name"
            )
            
            business_context = st.text_area(
                "Business Context & Objectives:",
                placeholder="e.g., 'We want to understand customer churn patterns and identify high-value segments for retention campaigns. Focus on revenue impact and actionable recommendations for the marketing team.'",
                height=120,
                help="Provide context about your business goals and what insights you're looking for"
            )
            
            if st.button("🚀 Generate Comprehensive Business Analysis", type="primary"):
                if analysis_name.strip() and business_context.strip():
                    result = create_and_execute_business_analysis(
                        st.session_state.uploaded_files_metadata,
                        business_context,
                        analysis_name
                    )
                    
                    st.session_state.current_analysis_result = result
                    st.rerun()
                else:
                    st.warning("Please provide both analysis name and business context.")
        else:
            st.info("👆 Upload business data files to start analysis.")
    
    with col2:
        st.markdown("## 📊 Analysis Results")
        
        if hasattr(st.session_state, 'current_analysis_result'):
            display_analysis_result(st.session_state.current_analysis_result)
        else:
            st.info("Generate business analysis to see results here.")
        
        # Display notebook history
        display_notebook_history()
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666;">
    📊 AI Business Analysis | Powered by Amazon Bedrock & Databricks | DeepAgents Framework
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
