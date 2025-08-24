#!/usr/bin/env python3
"""
Databricks notebook link generation utilities.
"""

import json
from typing import Dict, Any, Optional

def generate_notebook_url(workspace_url: str, cluster_id: str, context_id: str = None, command_id: str = None) -> str:
    """
    Generate URL to Databricks notebook/command execution.
    
    Args:
        workspace_url: Databricks workspace URL
        cluster_id: Cluster ID where code is executing
        context_id: Execution context ID (optional)
        command_id: Command ID (optional)
        
    Returns:
        URL to the Databricks notebook or cluster page
    """
    
    base_url = workspace_url.rstrip('/')
    
    # If we have context and command IDs, link to the specific execution
    if context_id and command_id:
        # This would be the ideal link, but Databricks doesn't expose direct command URLs
        # So we'll link to the cluster's notebook interface
        return f"{base_url}/#/setting/clusters/{cluster_id}/sparkUi"
    
    # Link to cluster's Spark UI or notebook interface
    return f"{base_url}/#/setting/clusters/{cluster_id}/sparkUi"

def generate_cluster_notebook_url(workspace_url: str, cluster_id: str) -> str:
    """Generate URL to create/access notebook on the cluster."""
    base_url = workspace_url.rstrip('/')
    return f"{base_url}/#/notebook/create?clusterId={cluster_id}"

def generate_cluster_logs_url(workspace_url: str, cluster_id: str) -> str:
    """Generate URL to cluster logs."""
    base_url = workspace_url.rstrip('/')
    return f"{base_url}/#/setting/clusters/{cluster_id}/eventLogs"

def generate_spark_ui_url(workspace_url: str, cluster_id: str) -> str:
    """Generate URL to Spark UI."""
    base_url = workspace_url.rstrip('/')
    return f"{base_url}/#/setting/clusters/{cluster_id}/sparkUi"

def generate_dbfs_browser_url(workspace_url: str, path: str = "/FileStore/shared_uploads/agent_data/") -> str:
    """Generate URL to DBFS file browser."""
    base_url = workspace_url.rstrip('/')
    return f"{base_url}/#/data/browse{path}"

def create_notebook_links_section(workspace_url: str, cluster_id: str, execution_result: Dict[str, Any]) -> Dict[str, str]:
    """
    Create a comprehensive set of Databricks links for the execution.
    
    Returns:
        Dictionary of link names and URLs
    """
    
    links = {
        "🚀 Create New Notebook": generate_cluster_notebook_url(workspace_url, cluster_id),
        "⚡ Spark UI": generate_spark_ui_url(workspace_url, cluster_id),
        "📋 Cluster Logs": generate_cluster_logs_url(workspace_url, cluster_id),
        "📁 DBFS Browser": generate_dbfs_browser_url(workspace_url),
        "🖥️ Cluster Details": f"{workspace_url.rstrip('/')}/#/setting/clusters/{cluster_id}/configuration"
    }
    
    # Add execution-specific links if available
    if execution_result.get('context_id') and execution_result.get('command_id'):
        context_id = execution_result['context_id']
        command_id = execution_result['command_id']
        
        # Note: Databricks doesn't provide direct URLs to command executions
        # But we can provide helpful links to monitor the execution
        links["🔍 Monitor Execution"] = generate_spark_ui_url(workspace_url, cluster_id)
    
    return links

def format_notebook_links_html(links: Dict[str, str]) -> str:
    """Format notebook links as HTML for Streamlit display."""
    
    html_links = []
    for name, url in links.items():
        html_links.append(f'<a href="{url}" target="_blank" style="margin-right: 15px; text-decoration: none;">{name}</a>')
    
    return '<div style="background-color: #f0f2f6; padding: 15px; border-radius: 8px; margin: 10px 0;">' + \
           '<strong>🔗 Databricks Links:</strong><br><br>' + \
           '<br>'.join(html_links) + \
           '</div>'

def create_execution_monitoring_section(workspace_url: str, cluster_id: str, execution_result: Dict[str, Any]) -> str:
    """Create a monitoring section with live links."""
    
    base_url = workspace_url.rstrip('/')
    
    monitoring_html = f"""
    <div style="background-color: #e8f5e8; border-left: 4px solid #4caf50; padding: 15px; border-radius: 8px; margin: 10px 0;">
        <h4>🔍 Live Execution Monitoring</h4>
        
        <p><strong>Cluster:</strong> {cluster_id}</p>
        
        <div style="margin: 10px 0;">
            <strong>📊 Monitor Execution:</strong><br>
            <a href="{base_url}/#/setting/clusters/{cluster_id}/sparkUi" target="_blank">
                🚀 Open Spark UI - See live job progress, stages, and tasks
            </a>
        </div>
        
        <div style="margin: 10px 0;">
            <strong>📝 Create Notebook:</strong><br>
            <a href="{base_url}/#/notebook/create?clusterId={cluster_id}" target="_blank">
                📓 Create new notebook on this cluster to run more code
            </a>
        </div>
        
        <div style="margin: 10px 0;">
            <strong>📋 View Logs:</strong><br>
            <a href="{base_url}/#/setting/clusters/{cluster_id}/eventLogs" target="_blank">
                📜 Check cluster event logs for detailed execution info
            </a>
        </div>
        
        <div style="margin: 10px 0;">
            <strong>📁 Browse Files:</strong><br>
            <a href="{base_url}/#/data/browse/FileStore/shared_uploads/agent_data/" target="_blank">
                🗂️ View uploaded files in DBFS
            </a>
        </div>
    </div>
    """
    
    return monitoring_html
