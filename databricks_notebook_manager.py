#!/usr/bin/env python3
"""
Databricks Notebook Management
Creates and manages analysis notebooks in specific workspace folders.
"""

import requests
import json
import base64
from datetime import datetime
from typing import Dict, List, Any, Optional

class DatabricksNotebookManager:
    """Manages Databricks notebooks for business analysis."""
    
    def __init__(self, workspace_url: str, access_token: str):
        self.workspace_url = workspace_url.rstrip('/')
        self.access_token = access_token
        self.headers = {
            'Authorization': f'Bearer {access_token}',
            'Content-Type': 'application/json'
        }
        self.base_folder = "/Workspace/Users/vikash.srivastava@nykaa.com/eda-hackathon"
    
    def create_analysis_notebook(self, notebook_name: str, notebook_content: str, 
                               analysis_type: str = "business_analysis") -> Dict[str, Any]:
        """Create a new analysis notebook in the specified folder."""
        
        # Ensure folder exists
        folder_result = self._ensure_folder_exists()
        if folder_result['status'] != 'success':
            return folder_result
        
        # Generate unique notebook name with timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_name = f"{analysis_type}_{notebook_name}_{timestamp}"
        notebook_path = f"{self.base_folder}/{unique_name}"
        
        try:
            # Convert notebook content to base64
            content_bytes = notebook_content.encode('utf-8')
            content_b64 = base64.b64encode(content_bytes).decode('utf-8')
            
            # Create notebook
            response = requests.post(
                f"{self.workspace_url}/api/2.0/workspace/import",
                headers=self.headers,
                json={
                    'path': notebook_path,
                    'format': 'SOURCE',
                    'language': 'PYTHON',
                    'content': content_b64,
                    'overwrite': True
                }
            )
            
            if response.status_code == 200:
                notebook_url = f"{self.workspace_url}/#notebook/{notebook_path}"
                
                return {
                    'status': 'success',
                    'notebook_path': notebook_path,
                    'notebook_url': notebook_url,
                    'notebook_name': unique_name,
                    'message': f'Notebook created successfully: {unique_name}'
                }
            else:
                return {
                    'status': 'error',
                    'message': f'Failed to create notebook: {response.status_code} - {response.text}'
                }
                
        except Exception as e:
            return {
                'status': 'error',
                'message': f'Error creating notebook: {str(e)}'
            }
    
    def _ensure_folder_exists(self) -> Dict[str, Any]:
        """Ensure the analysis folder exists."""
        
        try:
            # Check if folder exists
            response = requests.get(
                f"{self.workspace_url}/api/2.0/workspace/get-status",
                headers=self.headers,
                params={'path': self.base_folder}
            )
            
            if response.status_code == 200:
                return {'status': 'success', 'message': 'Folder exists'}
            
            # Create folder if it doesn't exist
            response = requests.post(
                f"{self.workspace_url}/api/2.0/workspace/mkdirs",
                headers=self.headers,
                json={'path': self.base_folder}
            )
            
            if response.status_code == 200:
                return {'status': 'success', 'message': 'Folder created'}
            else:
                return {
                    'status': 'error',
                    'message': f'Failed to create folder: {response.status_code} - {response.text}'
                }
                
        except Exception as e:
            return {
                'status': 'error',
                'message': f'Error managing folder: {str(e)}'
            }
    
    def list_analysis_notebooks(self) -> Dict[str, Any]:
        """List all analysis notebooks in the folder."""
        
        try:
            response = requests.get(
                f"{self.workspace_url}/api/2.0/workspace/list",
                headers=self.headers,
                params={'path': self.base_folder}
            )
            
            if response.status_code == 200:
                objects = response.json().get('objects', [])
                notebooks = [
                    {
                        'name': obj['path'].split('/')[-1],
                        'path': obj['path'],
                        'url': f"{self.workspace_url}/#notebook{obj['path']}",
                        'modified_at': obj.get('modified_at', 0)
                    }
                    for obj in objects
                    if obj.get('object_type') == 'NOTEBOOK'
                ]
                
                return {
                    'status': 'success',
                    'notebooks': notebooks,
                    'count': len(notebooks)
                }
            else:
                return {
                    'status': 'error',
                    'message': f'Failed to list notebooks: {response.status_code} - {response.text}'
                }
                
        except Exception as e:
            return {
                'status': 'error',
                'message': f'Error listing notebooks: {str(e)}'
            }
    
    def execute_notebook(self, notebook_path: str, cluster_id: str) -> Dict[str, Any]:
        """Execute a notebook on the specified cluster."""
        
        try:
            # Submit notebook run
            response = requests.post(
                f"{self.workspace_url}/api/2.1/jobs/runs/submit",
                headers=self.headers,
                json={
                    'run_name': f'Analysis_Run_{datetime.now().strftime("%Y%m%d_%H%M%S")}',
                    'existing_cluster_id': cluster_id,
                    'notebook_task': {
                        'notebook_path': notebook_path,
                        'base_parameters': {}
                    },
                    'timeout_seconds': 3600  # 1 hour timeout
                }
            )
            
            if response.status_code == 200:
                run_data = response.json()
                run_id = run_data['run_id']
                
                return {
                    'status': 'success',
                    'run_id': run_id,
                    'run_url': f"{self.workspace_url}/#job/{run_id}/run/1",
                    'message': f'Notebook execution started: Run ID {run_id}'
                }
            else:
                return {
                    'status': 'error',
                    'message': f'Failed to execute notebook: {response.status_code} - {response.text}'
                }
                
        except Exception as e:
            return {
                'status': 'error',
                'message': f'Error executing notebook: {str(e)}'
            }
    
    def get_run_status(self, run_id: int) -> Dict[str, Any]:
        """Get the status of a notebook run."""
        
        try:
            response = requests.get(
                f"{self.workspace_url}/api/2.1/jobs/runs/get",
                headers=self.headers,
                params={'run_id': run_id}
            )
            
            if response.status_code == 200:
                run_data = response.json()
                
                return {
                    'status': 'success',
                    'run_data': run_data,
                    'state': run_data.get('state', {}),
                    'run_url': f"{self.workspace_url}/#job/{run_id}/run/1"
                }
            else:
                return {
                    'status': 'error',
                    'message': f'Failed to get run status: {response.status_code} - {response.text}'
                }
                
        except Exception as e:
            return {
                'status': 'error',
                'message': f'Error getting run status: {str(e)}'
            }
    
    def create_folder_structure(self) -> Dict[str, Any]:
        """Create organized folder structure for different analysis types."""
        
        folders = [
            f"{self.base_folder}/customer_analysis",
            f"{self.base_folder}/sales_analysis", 
            f"{self.base_folder}/financial_analysis",
            f"{self.base_folder}/marketing_analysis",
            f"{self.base_folder}/operational_analysis",
            f"{self.base_folder}/archived_analysis"
        ]
        
        results = []
        
        for folder in folders:
            try:
                response = requests.post(
                    f"{self.workspace_url}/api/2.0/workspace/mkdirs",
                    headers=self.headers,
                    json={'path': folder}
                )
                
                if response.status_code == 200:
                    results.append({'folder': folder, 'status': 'created'})
                else:
                    results.append({'folder': folder, 'status': 'error', 'message': response.text})
                    
            except Exception as e:
                results.append({'folder': folder, 'status': 'error', 'message': str(e)})
        
        return {
            'status': 'success',
            'results': results,
            'base_folder': self.base_folder
        }

def create_notebook_manager(workspace_url: str, access_token: str) -> DatabricksNotebookManager:
    """Create a notebook manager instance."""
    return DatabricksNotebookManager(workspace_url, access_token)
