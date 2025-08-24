#!/usr/bin/env python3
"""
Databricks Integration Module
Handles real Databricks API connections and code execution.
"""

import requests
import json
import time
import base64
from typing import Dict, List, Any, Optional
from datetime import datetime
import os

class DatabricksClient:
    """Client for interacting with Databricks REST API."""
    
    def __init__(self, workspace_url: str, access_token: str):
        """
        Initialize Databricks client.
        
        Args:
            workspace_url: Databricks workspace URL (e.g., https://your-workspace.databricks.com)
            access_token: Databricks personal access token
        """
        self.workspace_url = workspace_url.rstrip('/')
        self.access_token = access_token
        self.headers = {
            'Authorization': f'Bearer {access_token}',
            'Content-Type': 'application/json'
        }
    
    def test_connection(self) -> Dict[str, Any]:
        """Test connection to Databricks workspace."""
        try:
            response = requests.get(
                f"{self.workspace_url}/api/2.0/clusters/list",
                headers=self.headers,
                timeout=10
            )
            
            if response.status_code == 200:
                return {
                    'status': 'success',
                    'message': 'Successfully connected to Databricks',
                    'clusters': response.json().get('clusters', [])
                }
            else:
                return {
                    'status': 'error',
                    'message': f'Connection failed: {response.status_code} - {response.text}'
                }
        except Exception as e:
            return {
                'status': 'error',
                'message': f'Connection error: {str(e)}'
            }
    
    def list_clusters(self) -> List[Dict[str, Any]]:
        """List available clusters."""
        try:
            response = requests.get(
                f"{self.workspace_url}/api/2.0/clusters/list",
                headers=self.headers
            )
            
            if response.status_code == 200:
                return response.json().get('clusters', [])
            else:
                return []
        except Exception:
            return []
    
    def get_cluster_status(self, cluster_id: str) -> Dict[str, Any]:
        """Get cluster status."""
        try:
            response = requests.get(
                f"{self.workspace_url}/api/2.0/clusters/get",
                headers=self.headers,
                params={'cluster_id': cluster_id}
            )
            
            if response.status_code == 200:
                cluster_info = response.json()
                return {
                    'status': 'success',
                    'state': cluster_info.get('state', 'UNKNOWN'),
                    'cluster_info': cluster_info
                }
            else:
                return {
                    'status': 'error',
                    'message': f'Failed to get cluster status: {response.text}'
                }
        except Exception as e:
            return {
                'status': 'error',
                'message': f'Error getting cluster status: {str(e)}'
            }
    
    def start_cluster(self, cluster_id: str) -> Dict[str, Any]:
        """Start a cluster."""
        try:
            response = requests.post(
                f"{self.workspace_url}/api/2.0/clusters/start",
                headers=self.headers,
                json={'cluster_id': cluster_id}
            )
            
            if response.status_code == 200:
                return {'status': 'success', 'message': 'Cluster start initiated'}
            else:
                return {
                    'status': 'error',
                    'message': f'Failed to start cluster: {response.text}'
                }
        except Exception as e:
            return {
                'status': 'error',
                'message': f'Error starting cluster: {str(e)}'
            }
    
    def execute_code(self, cluster_id: str, code: str, language: str = 'python') -> Dict[str, Any]:
        """
        Execute code on a Databricks cluster.
        
        Args:
            cluster_id: ID of the cluster to execute on
            code: Code to execute
            language: Programming language (python, scala, sql, r)
            
        Returns:
            Execution result with status, output, and execution details
        """
        
        # Create execution context
        context_response = requests.post(
            f"{self.workspace_url}/api/1.2/contexts/create",
            headers=self.headers,
            json={
                'clusterId': cluster_id,
                'language': language
            }
        )
        
        if context_response.status_code != 200:
            return {
                'status': 'error',
                'message': f'Failed to create execution context: {context_response.text}'
            }
        
        context_id = context_response.json()['id']
        
        try:
            # Execute the code
            execution_response = requests.post(
                f"{self.workspace_url}/api/1.2/commands/execute",
                headers=self.headers,
                json={
                    'clusterId': cluster_id,
                    'contextId': context_id,
                    'language': language,
                    'command': code
                }
            )
            
            if execution_response.status_code != 200:
                return {
                    'status': 'error',
                    'message': f'Failed to execute code: {execution_response.text}'
                }
            
            command_id = execution_response.json()['id']
            
            # Poll for results
            max_wait_time = 300  # 5 minutes
            poll_interval = 2    # 2 seconds
            start_time = time.time()
            
            while time.time() - start_time < max_wait_time:
                status_response = requests.get(
                    f"{self.workspace_url}/api/1.2/commands/status",
                    headers=self.headers,
                    params={
                        'clusterId': cluster_id,
                        'contextId': context_id,
                        'commandId': command_id
                    }
                )
                
                if status_response.status_code == 200:
                    status_data = status_response.json()
                    
                    if status_data['status'] == 'Finished':
                        return {
                            'status': 'success',
                            'execution_time': time.time() - start_time,
                            'results': status_data.get('results', {}),
                            'command_id': command_id,
                            'context_id': context_id
                        }
                    elif status_data['status'] == 'Error':
                        return {
                            'status': 'error',
                            'message': 'Code execution failed',
                            'error_details': status_data.get('results', {}),
                            'execution_time': time.time() - start_time
                        }
                    elif status_data['status'] == 'Cancelled':
                        return {
                            'status': 'cancelled',
                            'message': 'Code execution was cancelled',
                            'execution_time': time.time() - start_time
                        }
                
                time.sleep(poll_interval)
            
            return {
                'status': 'timeout',
                'message': 'Code execution timed out',
                'execution_time': time.time() - start_time
            }
            
        finally:
            # Clean up context
            try:
                requests.post(
                    f"{self.workspace_url}/api/1.2/contexts/destroy",
                    headers=self.headers,
                    json={
                        'clusterId': cluster_id,
                        'contextId': context_id
                    }
                )
            except:
                pass  # Ignore cleanup errors
    
    def upload_file_to_dbfs(self, local_path: str, dbfs_path: str) -> Dict[str, Any]:
        """Upload a file to Databricks File System (DBFS)."""
        try:
            with open(local_path, 'rb') as f:
                file_content = f.read()
            
            # Create the file
            create_response = requests.post(
                f"{self.workspace_url}/api/2.0/dbfs/create",
                headers=self.headers,
                json={
                    'path': dbfs_path,
                    'overwrite': True
                }
            )
            
            if create_response.status_code != 200:
                return {
                    'status': 'error',
                    'message': f'Failed to create DBFS file: {create_response.text}'
                }
            
            handle = create_response.json()['handle']
            
            # Upload file content in chunks
            chunk_size = 1024 * 1024  # 1MB chunks
            offset = 0
            
            while offset < len(file_content):
                chunk = file_content[offset:offset + chunk_size]
                encoded_chunk = base64.b64encode(chunk).decode('utf-8')
                
                add_response = requests.post(
                    f"{self.workspace_url}/api/2.0/dbfs/add-block",
                    headers=self.headers,
                    json={
                        'handle': handle,
                        'data': encoded_chunk
                    }
                )
                
                if add_response.status_code != 200:
                    return {
                        'status': 'error',
                        'message': f'Failed to upload chunk: {add_response.text}'
                    }
                
                offset += chunk_size
            
            # Close the file
            close_response = requests.post(
                f"{self.workspace_url}/api/2.0/dbfs/close",
                headers=self.headers,
                json={'handle': handle}
            )
            
            if close_response.status_code == 200:
                return {
                    'status': 'success',
                    'message': f'File uploaded to {dbfs_path}',
                    'dbfs_path': dbfs_path
                }
            else:
                return {
                    'status': 'error',
                    'message': f'Failed to close file: {close_response.text}'
                }
                
        except Exception as e:
            return {
                'status': 'error',
                'message': f'Upload error: {str(e)}'
            }

class CodeExecutionTracker:
    """Track code execution for analysis understanding."""
    
    def __init__(self):
        self.execution_history = []
    
    def log_execution(self, code: str, result: Dict[str, Any], metadata: Dict[str, Any] = None):
        """Log a code execution."""
        log_entry = {
            'timestamp': datetime.now(),
            'code': code,
            'result': result,
            'metadata': metadata or {},
            'execution_id': len(self.execution_history) + 1
        }
        self.execution_history.append(log_entry)
        return log_entry
    
    def get_execution_summary(self) -> Dict[str, Any]:
        """Get summary of all executions."""
        if not self.execution_history:
            return {'total_executions': 0}
        
        successful = sum(1 for entry in self.execution_history if entry['result'].get('status') == 'success')
        failed = sum(1 for entry in self.execution_history if entry['result'].get('status') == 'error')
        
        total_time = sum(entry['result'].get('execution_time', 0) for entry in self.execution_history)
        
        return {
            'total_executions': len(self.execution_history),
            'successful': successful,
            'failed': failed,
            'success_rate': successful / len(self.execution_history) * 100,
            'total_execution_time': total_time,
            'average_execution_time': total_time / len(self.execution_history) if self.execution_history else 0
        }
    
    def get_code_patterns(self) -> Dict[str, int]:
        """Analyze patterns in generated code."""
        patterns = {}
        
        for entry in self.execution_history:
            code = entry['code'].lower()
            
            # Count common operations
            if 'dataframe' in code or 'df.' in code:
                patterns['dataframe_operations'] = patterns.get('dataframe_operations', 0) + 1
            if 'plot' in code or 'chart' in code or 'visualization' in code:
                patterns['visualizations'] = patterns.get('visualizations', 0) + 1
            if 'groupby' in code or 'group_by' in code:
                patterns['grouping'] = patterns.get('grouping', 0) + 1
            if 'join' in code:
                patterns['joins'] = patterns.get('joins', 0) + 1
            if 'machine learning' in code or 'ml' in code or 'model' in code:
                patterns['machine_learning'] = patterns.get('machine_learning', 0) + 1
            if 'sql' in code or 'spark.sql' in code:
                patterns['sql_queries'] = patterns.get('sql_queries', 0) + 1
        
        return patterns

def load_databricks_config() -> Dict[str, str]:
    """Load Databricks configuration from environment or config file."""
    config = {}
    
    # Try environment variables first
    config['workspace_url'] = os.getenv('DATABRICKS_WORKSPACE_URL', '')
    config['access_token'] = os.getenv('DATABRICKS_ACCESS_TOKEN', '')
    config['default_cluster_id'] = os.getenv('DATABRICKS_CLUSTER_ID', '')
    config['notebook_path'] = os.getenv('DATABRICKS_NOTEBOOK_PATH', '')
    config['data_upload_path'] = os.getenv('DATABRICKS_DATA_PATH', '')
    
    # Try config file if environment variables not set
    config_file = 'databricks_config.json'
    if os.path.exists(config_file):
        try:
            with open(config_file, 'r') as f:
                file_config = json.load(f)
                # Update config with file values, but don't override existing env vars
                for key, value in file_config.items():
                    if not config.get(key):
                        config[key] = value
        except Exception:
            pass
    
    return config

def create_databricks_client() -> Optional[DatabricksClient]:
    """Create and test Databricks client."""
    config = load_databricks_config()
    
    if not config.get('workspace_url') or not config.get('access_token'):
        return None
    
    try:
        client = DatabricksClient(config['workspace_url'], config['access_token'])
        test_result = client.test_connection()
        
        if test_result['status'] == 'success':
            return client
        else:
            return None
    except Exception:
        return None

# Global execution tracker
execution_tracker = CodeExecutionTracker()
