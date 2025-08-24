#!/usr/bin/env python3
"""
Setup script for Databricks integration.
Helps configure the connection and test the setup.
"""

import json
import os
import sys
from datetime import datetime

def create_config_file():
    """Create Databricks configuration file interactively."""
    
    print("🔧 Databricks Configuration Setup")
    print("=" * 40)
    
    # Get workspace URL
    workspace_url = input("Enter your Databricks workspace URL (e.g., https://your-workspace.databricks.com): ").strip()
    
    if not workspace_url.startswith('https://'):
        workspace_url = 'https://' + workspace_url
    
    # Get access token
    print("\n📋 To get your access token:")
    print("1. Go to your Databricks workspace")
    print("2. Click on your profile (top right)")
    print("3. Go to 'User Settings'")
    print("4. Click on 'Access Tokens' tab")
    print("5. Click 'Generate New Token'")
    print("6. Copy the generated token")
    
    access_token = input("\nEnter your Databricks access token: ").strip()
    
    # Get cluster ID (optional)
    print("\n📋 To get your cluster ID (optional):")
    print("1. Go to 'Compute' in your Databricks workspace")
    print("2. Click on your cluster name")
    print("3. Copy the cluster ID from the URL or cluster details")
    
    cluster_id = input("\nEnter your default cluster ID (optional, press Enter to skip): ").strip()
    
    # Create configuration
    config = {
        "workspace_url": workspace_url,
        "access_token": access_token,
        "default_cluster_id": cluster_id if cluster_id else "",
        "dbfs_upload_path": "/FileStore/shared_uploads/agent_data/",
        "execution_timeout": 300,
        "poll_interval": 2,
        "auto_start_cluster": True,
        "preferred_cluster_size": "small",
        "spark_version": "latest",
        "node_type": "i3.xlarge"
    }
    
    # Save configuration
    config_file = "databricks_config.json"
    
    try:
        with open(config_file, 'w') as f:
            json.dump(config, f, indent=2)
        
        print(f"\n✅ Configuration saved to {config_file}")
        return config
        
    except Exception as e:
        print(f"\n❌ Failed to save configuration: {e}")
        return None

def test_connection(config):
    """Test the Databricks connection."""
    
    print("\n🧪 Testing Databricks Connection")
    print("=" * 35)
    
    try:
        # Import here to avoid issues if modules aren't available
        from databricks_integration import DatabricksClient
        
        client = DatabricksClient(config['workspace_url'], config['access_token'])
        
        print("🔗 Testing connection...")
        test_result = client.test_connection()
        
        if test_result['status'] == 'success':
            print("✅ Connection successful!")
            
            clusters = test_result.get('clusters', [])
            if clusters:
                print(f"\n📊 Found {len(clusters)} clusters:")
                for i, cluster in enumerate(clusters[:5], 1):  # Show first 5
                    state = cluster.get('state', 'UNKNOWN')
                    name = cluster.get('cluster_name', 'Unnamed')
                    cluster_id = cluster.get('cluster_id', 'No ID')
                    print(f"  {i}. {name} ({state}) - ID: {cluster_id}")
                
                if len(clusters) > 5:
                    print(f"  ... and {len(clusters) - 5} more clusters")
            else:
                print("⚠️  No clusters found")
            
            return True
            
        else:
            print(f"❌ Connection failed: {test_result['message']}")
            return False
            
    except ImportError:
        print("❌ Databricks integration module not found")
        print("Make sure databricks_integration.py is in the same directory")
        return False
    except Exception as e:
        print(f"❌ Connection test failed: {e}")
        return False

def setup_environment_variables(config):
    """Setup environment variables as an alternative to config file."""
    
    print("\n🌍 Environment Variables Setup")
    print("=" * 32)
    
    print("You can also set these environment variables instead of using a config file:")
    print()
    print("export DATABRICKS_WORKSPACE_URL=\"" + config['workspace_url'] + "\"")
    print("export DATABRICKS_ACCESS_TOKEN=\"" + config['access_token'] + "\"")
    
    if config.get('default_cluster_id'):
        print("export DATABRICKS_DEFAULT_CLUSTER=\"" + config['default_cluster_id'] + "\"")
    
    print("\nAdd these to your ~/.bashrc or ~/.zshrc to make them permanent.")

def create_sample_analysis():
    """Create a sample analysis script."""
    
    sample_code = '''#!/usr/bin/env python3
"""
Sample Databricks Analysis Script
Demonstrates how to use the AI code generator.
"""

import streamlit as st
import pandas as pd
import numpy as np

# Create sample data
def create_sample_data():
    """Create sample CSV data for testing."""
    
    np.random.seed(42)
    
    # Sample sales data
    data = {
        'date': pd.date_range('2023-01-01', periods=1000, freq='D'),
        'product': np.random.choice(['Product A', 'Product B', 'Product C', 'Product D'], 1000),
        'region': np.random.choice(['North', 'South', 'East', 'West'], 1000),
        'sales': np.random.normal(1000, 200, 1000),
        'quantity': np.random.poisson(10, 1000),
        'customer_satisfaction': np.random.uniform(1, 5, 1000)
    }
    
    df = pd.DataFrame(data)
    df['sales'] = np.maximum(df['sales'], 0)  # Ensure positive sales
    
    return df

def main():
    """Main function to create sample data."""
    
    print("📊 Creating sample data for Databricks analysis...")
    
    # Create sample data
    df = create_sample_data()
    
    # Save to CSV
    filename = 'sample_sales_data.csv'
    df.to_csv(filename, index=False)
    
    print(f"✅ Sample data saved to {filename}")
    print(f"📈 Data shape: {df.shape[0]} rows × {df.shape[1]} columns")
    print(f"📅 Date range: {df['date'].min()} to {df['date'].max()}")
    
    print("\\n🚀 You can now:")
    print("1. Upload this CSV file to the Databricks app")
    print("2. Try analysis requests like:")
    print("   - 'Create a sales trend analysis by product and region'")
    print("   - 'Generate correlation analysis between sales and satisfaction'")
    print("   - 'Perform customer segmentation based on purchase patterns'")
    print("   - 'Create visualizations showing seasonal trends'")

if __name__ == "__main__":
    main()
'''
    
    try:
        with open('sample_analysis.py', 'w') as f:
            f.write(sample_code)
        print("\n📝 Sample analysis script created: sample_analysis.py")
        print("Run it to generate sample data for testing")
    except Exception as e:
        print(f"\n❌ Failed to create sample script: {e}")

def main():
    """Main setup function."""
    
    print("🚀 Databricks AI Code Generator Setup")
    print("=" * 40)
    print(f"Setup started at: {datetime.now()}")
    print()
    
    # Check if config already exists
    config_file = "databricks_config.json"
    if os.path.exists(config_file):
        print(f"⚠️  Configuration file {config_file} already exists.")
        overwrite = input("Do you want to overwrite it? (y/N): ").strip().lower()
        
        if overwrite != 'y':
            print("Setup cancelled.")
            return
    
    # Create configuration
    config = create_config_file()
    
    if not config:
        print("❌ Setup failed - could not create configuration")
        return
    
    # Test connection
    connection_ok = test_connection(config)
    
    if connection_ok:
        print("\n🎉 Setup completed successfully!")
        
        # Show environment variables option
        setup_environment_variables(config)
        
        # Create sample analysis script
        create_sample_analysis()
        
        print("\n📋 Next steps:")
        print("1. Run the Databricks app: streamlit run app_databricks.py")
        print("2. Upload some data files (or use sample_analysis.py to create test data)")
        print("3. Request analysis and watch the AI generate and execute code!")
        print("4. Monitor execution patterns in the analytics section")
        
    else:
        print("\n⚠️  Setup completed but connection test failed.")
        print("Please check your credentials and try again.")
        print("You can run this setup script again to reconfigure.")
    
    print(f"\n⏰ Setup completed at: {datetime.now()}")

if __name__ == "__main__":
    main()
'''
