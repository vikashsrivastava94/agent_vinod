#!/usr/bin/env python3
"""
Test Databricks connection with updated configuration
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from databricks_integration import create_databricks_client, load_databricks_config
import json

def test_connection():
    """Test the Databricks connection with updated config."""
    print("Testing Databricks connection...")
    
    # Load configuration
    config = load_databricks_config()
    print(f"Configuration loaded:")
    print(f"  Workspace URL: {config.get('workspace_url', 'Not set')}")
    print(f"  Access Token: {'*' * 20 if config.get('access_token') else 'Not set'}")
    print(f"  Cluster ID: {config.get('default_cluster_id', 'Not set')}")
    print(f"  Notebook Path: {config.get('notebook_path', 'Not set')}")
    print(f"  Data Upload Path: {config.get('data_upload_path', 'Not set')}")
    
    # Create client
    client = create_databricks_client()
    if not client:
        print("❌ Failed to create Databricks client")
        return False
    
    # Test connection
    result = client.test_connection()
    if result['status'] == 'success':
        print("✅ Successfully connected to Databricks!")
        clusters = result.get('clusters', [])
        print(f"Found {len(clusters)} clusters:")
        for cluster in clusters[:3]:  # Show first 3 clusters
            print(f"  - {cluster.get('cluster_name', 'Unknown')} ({cluster.get('cluster_id', 'No ID')})")
        return True
    else:
        print(f"❌ Connection failed: {result.get('message', 'Unknown error')}")
        return False

if __name__ == "__main__":
    test_connection()
