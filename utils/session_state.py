import streamlit as st
from typing import Dict, List, Any
import uuid
from datetime import datetime

def initialize_session_state():
    """Initialize all session state variables"""
    
    # Chat management
    if 'chats' not in st.session_state:
        st.session_state.chats = {}
    
    if 'folders' not in st.session_state:
        st.session_state.folders = {}
    
    if 'current_chat_id' not in st.session_state:
        st.session_state.current_chat_id = None
    
    # Create initial chat if none exists
    if not st.session_state.chats and not st.session_state.current_chat_id:
        create_initial_chat()
    
    # Model settings
    if 'current_model' not in st.session_state:
        st.session_state.current_model = "claude-3-5-sonnet-20241022"
    
    if 'model_params' not in st.session_state:
        st.session_state.model_params = {
            "temperature": 0.7,
            "max_tokens": 2000
        }
    
    # Data connector settings
    if 'data_connectors' not in st.session_state:
        st.session_state.data_connectors = {
            's3': {},
            'sql': {},
            'databricks': {}
        }
    
    # Analysis settings
    if 'analysis_settings' not in st.session_state:
        st.session_state.analysis_settings = {
            'auto_save': True,
            'show_code': True,
            'show_thinking': True,
            'plot_theme': 'plotly',
            'plot_width': 800,
            'plot_height': 500,
            'execution_timeout': 60
        }
    
    # Context for current session
    if 'context' not in st.session_state:
        st.session_state.context = {
            'data_paths': [],
            'code_blocks': [],
            'variables': {}
        }
    
    # Databricks clusters
    if 'databricks_clusters' not in st.session_state:
        st.session_state.databricks_clusters = []
    
    # Dialog states
    if 'show_code_dialog' not in st.session_state:
        st.session_state.show_code_dialog = False
    
    if 'show_data_dialog' not in st.session_state:
        st.session_state.show_data_dialog = False
    
    # Input clearing flag
    if 'clear_input' not in st.session_state:
        st.session_state.clear_input = False

def create_initial_chat():
    """Create the first chat when app starts"""
    
    chat_id = str(uuid.uuid4())
    chat_data = {
        'id': chat_id,
        'title': 'Welcome Chat',
        'created_at': datetime.now().isoformat(),
        'messages': [],
        'folder_id': None
    }
    
    st.session_state.chats[chat_id] = chat_data
    st.session_state.current_chat_id = chat_id

def reset_session_state():
    """Reset all session state (useful for debugging)"""
    
    keys_to_keep = ['data_connectors', 'analysis_settings']
    
    for key in list(st.session_state.keys()):
        if key not in keys_to_keep:
            del st.session_state[key]
    
    initialize_session_state()

def get_session_summary() -> Dict[str, Any]:
    """Get summary of current session state"""
    
    return {
        'total_chats': len(st.session_state.chats),
        'total_folders': len(st.session_state.folders),
        'current_chat': st.session_state.current_chat_id,
        'current_model': st.session_state.current_model,
        'context_items': {
            'data_paths': len(st.session_state.context.get('data_paths', [])),
            'code_blocks': len(st.session_state.context.get('code_blocks', [])),
            'variables': len(st.session_state.context.get('variables', {}))
        }
    }
