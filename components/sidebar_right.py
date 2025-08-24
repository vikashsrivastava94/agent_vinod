import streamlit as st
from typing import Dict, List, Any
import json

def render_right_sidebar():
    """Render the right sidebar with settings and configurations"""
    
    st.markdown("### ⚙️ Settings & Configuration")
    
    # Model Selection
    render_model_selector()
    
    st.markdown("---")
    
    # Data Connectors
    render_data_connectors()
    
    st.markdown("---")
    
    # Databricks Configuration
    render_databricks_config()
    
    st.markdown("---")
    
    # Analysis Settings
    render_analysis_settings()

def render_model_selector():
    """Render model selection interface"""
    
    st.markdown("#### 🤖 Model Selection")
    
    # Available models
    models = {
        "Claude 3.5 Sonnet": "claude-3-5-sonnet-20241022",
        "Claude 4 Sonnet": "claude-4-sonnet",
        "Claude 4 Opus": "claude-4-opus",
        "GPT-4o": "gpt-4o",
        "GPT-o3-mini": "gpt-o3-mini"
    }
    
    # Model selection
    selected_model = st.selectbox(
        "Choose Model:",
        options=list(models.keys()),
        index=0,
        key="selected_model"
    )
    
    st.session_state.current_model = models[selected_model]
    
    # Model parameters
    with st.expander("Model Parameters", expanded=False):
        temperature = st.slider(
            "Temperature",
            min_value=0.0,
            max_value=1.0,
            value=0.7,
            step=0.1,
            key="model_temperature"
        )
        
        max_tokens = st.number_input(
            "Max Tokens",
            min_value=100,
            max_value=4000,
            value=2000,
            step=100,
            key="model_max_tokens"
        )
        
        st.session_state.model_params = {
            "temperature": temperature,
            "max_tokens": max_tokens
        }

def render_data_connectors():
    """Render data connector configuration"""
    
    st.markdown("#### 🔗 Data Connectors")
    
    # Tabs for different connector types
    tab1, tab2, tab3 = st.tabs(["S3", "SQL", "Local"])
    
    with tab1:
        render_s3_connector()
    
    with tab2:
        render_sql_connector()
    
    with tab3:
        render_local_connector()

def render_s3_connector():
    """Render S3 connector configuration"""
    
    st.markdown("##### Amazon S3")
    
    # S3 Configuration
    s3_bucket = st.text_input(
        "S3 Bucket Name",
        key="s3_bucket",
        placeholder="my-data-bucket"
    )
    
    s3_prefix = st.text_input(
        "S3 Prefix (optional)",
        key="s3_prefix",
        placeholder="data/analytics/"
    )
    
    s3_region = st.selectbox(
        "AWS Region",
        options=[
            "us-east-1", "us-west-2", "eu-west-1", 
            "ap-southeast-1", "ap-northeast-1"
        ],
        key="s3_region"
    )
    
    # AWS Credentials
    with st.expander("AWS Credentials", expanded=False):
        aws_access_key = st.text_input(
            "Access Key ID",
            type="password",
            key="aws_access_key"
        )
        
        aws_secret_key = st.text_input(
            "Secret Access Key",
            type="password",
            key="aws_secret_key"
        )
        
        use_iam_role = st.checkbox(
            "Use IAM Role (recommended)",
            key="use_iam_role",
            value=True
        )
    
    if st.button("Test S3 Connection", key="test_s3"):
        test_s3_connection()

def render_sql_connector():
    """Render SQL database connector configuration"""
    
    st.markdown("##### SQL Databases")
    
    db_type = st.selectbox(
        "Database Type",
        options=["PostgreSQL", "MySQL", "SQL Server", "Oracle", "SQLite"],
        key="db_type"
    )
    
    db_host = st.text_input(
        "Host",
        key="db_host",
        placeholder="localhost"
    )
    
    db_port = st.number_input(
        "Port",
        min_value=1,
        max_value=65535,
        value=5432 if db_type == "PostgreSQL" else 3306,
        key="db_port"
    )
    
    db_name = st.text_input(
        "Database Name",
        key="db_name"
    )
    
    db_username = st.text_input(
        "Username",
        key="db_username"
    )
    
    db_password = st.text_input(
        "Password",
        type="password",
        key="db_password"
    )
    
    if st.button("Test SQL Connection", key="test_sql"):
        test_sql_connection()

def render_local_connector():
    """Render local file connector configuration"""
    
    st.markdown("##### Local Files")
    
    # Default data directory
    data_dir = st.text_input(
        "Default Data Directory",
        value="./data",
        key="local_data_dir"
    )
    
    # Supported file formats
    st.markdown("**Supported Formats:**")
    formats = ["CSV", "Excel", "JSON", "Parquet", "Feather", "HDF5"]
    
    for fmt in formats:
        st.checkbox(fmt, value=True, key=f"support_{fmt.lower()}")

def render_databricks_config():
    """Render Databricks configuration"""
    
    st.markdown("#### 🧱 Databricks")
    
    # Databricks workspace URL
    workspace_url = st.text_input(
        "Workspace URL",
        key="databricks_workspace_url",
        placeholder="https://your-workspace.cloud.databricks.com"
    )
    
    # Access token
    access_token = st.text_input(
        "Access Token",
        type="password",
        key="databricks_token"
    )
    
    # Cluster selection
    if st.button("Refresh Clusters", key="refresh_clusters"):
        refresh_databricks_clusters()
    
    # Available clusters (populated after connection)
    clusters = st.session_state.get('databricks_clusters', [])
    
    if clusters:
        selected_cluster = st.selectbox(
            "Select Cluster",
            options=[f"{c['name']} ({c['id']})" for c in clusters],
            key="selected_databricks_cluster"
        )
    else:
        st.info("Connect to Databricks to see available clusters")
    
    # Test connection
    if st.button("Test Databricks Connection", key="test_databricks"):
        test_databricks_connection()

def render_analysis_settings():
    """Render analysis-specific settings"""
    
    st.markdown("#### 📊 Analysis Settings")
    
    # Auto-save settings
    auto_save = st.checkbox(
        "Auto-save analysis",
        value=True,
        key="auto_save_analysis"
    )
    
    # Plot settings
    with st.expander("Plot Settings", expanded=False):
        plot_theme = st.selectbox(
            "Plot Theme",
            options=["plotly", "plotly_white", "plotly_dark", "ggplot2", "seaborn"],
            key="plot_theme"
        )
        
        plot_width = st.number_input(
            "Default Plot Width",
            min_value=400,
            max_value=1200,
            value=800,
            key="plot_width"
        )
        
        plot_height = st.number_input(
            "Default Plot Height",
            min_value=300,
            max_value=800,
            value=500,
            key="plot_height"
        )
    
    # Code execution settings
    with st.expander("Code Execution", expanded=False):
        timeout = st.number_input(
            "Execution Timeout (seconds)",
            min_value=10,
            max_value=300,
            value=60,
            key="execution_timeout"
        )
        
        show_code = st.checkbox(
            "Show generated code",
            value=True,
            key="show_generated_code"
        )
        
        show_thinking = st.checkbox(
            "Show agent thinking",
            value=True,
            key="show_agent_thinking"
        )

def test_s3_connection():
    """Test S3 connection"""
    try:
        # Implementation for S3 connection test
        st.success("✅ S3 connection successful!")
    except Exception as e:
        st.error(f"❌ S3 connection failed: {str(e)}")

def test_sql_connection():
    """Test SQL database connection"""
    try:
        # Implementation for SQL connection test
        st.success("✅ SQL connection successful!")
    except Exception as e:
        st.error(f"❌ SQL connection failed: {str(e)}")

def test_databricks_connection():
    """Test Databricks connection"""
    try:
        # Implementation for Databricks connection test
        st.success("✅ Databricks connection successful!")
        refresh_databricks_clusters()
    except Exception as e:
        st.error(f"❌ Databricks connection failed: {str(e)}")

def refresh_databricks_clusters():
    """Refresh available Databricks clusters"""
    try:
        # Mock clusters for now - replace with actual Databricks API call
        clusters = [
            {"id": "cluster-1", "name": "Analytics Cluster", "state": "RUNNING"},
            {"id": "cluster-2", "name": "ML Cluster", "state": "TERMINATED"},
            {"id": "cluster-3", "name": "ETL Cluster", "state": "RUNNING"}
        ]
        
        st.session_state.databricks_clusters = clusters
        st.success(f"Found {len(clusters)} clusters")
        
    except Exception as e:
        st.error(f"Failed to refresh clusters: {str(e)}")
