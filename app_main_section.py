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
