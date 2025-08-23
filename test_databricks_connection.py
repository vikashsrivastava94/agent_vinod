#!/usr/bin/env python3
"""
Test Databricks connection with the provided credentials.
"""

import json
import requests
from datetime import datetime

def test_databricks_connection():
    """Test connection to Databricks with the configured credentials."""
    
    print("🔗 Testing Databricks Connection")
    print("=" * 40)
    print(f"⏰ Test started at: {datetime.now()}")
    
    # Load configuration
    try:
        with open('databricks_config.json', 'r') as f:
            config = json.load(f)
        print("✅ Configuration loaded successfully")
    except Exception as e:
        print(f"❌ Failed to load configuration: {e}")
        return False
    
    # Display configuration (without showing full token)
    workspace_url = config['workspace_url']
    access_token = config['access_token']
    cluster_id = config['default_cluster_id']
    
    print(f"🌐 Workspace URL: {workspace_url}")
    print(f"🔑 Access Token: {access_token[:8]}...{access_token[-4:]}")
    print(f"🖥️  Cluster ID: {cluster_id}")
    
    # Setup headers
    headers = {
        'Authorization': f'Bearer {access_token}',
        'Content-Type': 'application/json'
    }
    
    # Test 1: List clusters
    print("\n1. Testing cluster access...")
    try:
        response = requests.get(
            f"{workspace_url.rstrip('/')}/api/2.0/clusters/list",
            headers=headers,
            timeout=10
        )
        
        if response.status_code == 200:
            clusters = response.json().get('clusters', [])
            print(f"✅ Successfully connected! Found {len(clusters)} clusters")
            
            # Find our specific cluster
            target_cluster = None
            for cluster in clusters:
                if cluster.get('cluster_id') == cluster_id:
                    target_cluster = cluster
                    break
            
            if target_cluster:
                print(f"✅ Target cluster found: {target_cluster.get('cluster_name', 'Unnamed')}")
                print(f"   State: {target_cluster.get('state', 'Unknown')}")
                print(f"   Spark Version: {target_cluster.get('spark_version', 'Unknown')}")
                print(f"   Node Type: {target_cluster.get('node_type_id', 'Unknown')}")
            else:
                print(f"⚠️  Target cluster {cluster_id} not found in cluster list")
                print("Available clusters:")
                for cluster in clusters[:5]:  # Show first 5
                    print(f"   - {cluster.get('cluster_name', 'Unnamed')} ({cluster.get('cluster_id')}) - {cluster.get('state')}")
            
        else:
            print(f"❌ Failed to list clusters: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Connection failed - check workspace URL")
        return False
    except requests.exceptions.Timeout:
        print("❌ Connection timed out")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False
    
    # Test 2: Get specific cluster status
    print("\n2. Testing specific cluster access...")
    try:
        response = requests.get(
            f"{workspace_url.rstrip('/')}/api/2.0/clusters/get",
            headers=headers,
            params={'cluster_id': cluster_id},
            timeout=10
        )
        
        if response.status_code == 200:
            cluster_info = response.json()
            print(f"✅ Cluster details retrieved successfully")
            print(f"   Name: {cluster_info.get('cluster_name', 'Unnamed')}")
            print(f"   State: {cluster_info.get('state', 'Unknown')}")
            print(f"   Driver: {cluster_info.get('driver', {}).get('node_id', 'Unknown')}")
            
            # Check if cluster is ready for execution
            state = cluster_info.get('state', 'UNKNOWN')
            if state == 'RUNNING':
                print("✅ Cluster is RUNNING - ready for code execution!")
            elif state == 'TERMINATED':
                print("⚠️  Cluster is TERMINATED - will need to start before execution")
            elif state == 'PENDING':
                print("⏳ Cluster is PENDING - starting up")
            else:
                print(f"ℹ️  Cluster state: {state}")
                
        else:
            print(f"❌ Failed to get cluster details: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error getting cluster details: {e}")
        return False
    
    # Test 3: Test DBFS access
    print("\n3. Testing DBFS access...")
    try:
        response = requests.get(
            f"{workspace_url.rstrip('/')}/api/2.0/dbfs/list",
            headers=headers,
            params={'path': '/'},
            timeout=10
        )
        
        if response.status_code == 200:
            print("✅ DBFS access successful")
            
            # Try to create the upload directory
            upload_path = config.get('dbfs_upload_path', '/FileStore/shared_uploads/agent_data/')
            create_response = requests.post(
                f"{workspace_url.rstrip('/')}/api/2.0/dbfs/mkdirs",
                headers=headers,
                json={'path': upload_path}
            )
            
            if create_response.status_code == 200:
                print(f"✅ Upload directory ready: {upload_path}")
            else:
                print(f"⚠️  Could not create upload directory: {create_response.status_code}")
                
        else:
            print(f"❌ DBFS access failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error testing DBFS: {e}")
        return False
    
    print("\n" + "=" * 50)
    print("🎉 CONNECTION TEST SUCCESSFUL!")
    print("=" * 50)
    print("✅ All tests passed - Databricks is ready for use")
    print("\n🚀 You can now:")
    print("   1. Run: streamlit run app_databricks.py")
    print("   2. Upload data files")
    print("   3. Request AI code generation")
    print("   4. Execute code in your Databricks cluster")
    
    return True

if __name__ == "__main__":
    test_databricks_connection()
