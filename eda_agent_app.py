import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import json
import os
from typing import Dict, List, Any
import uuid
from pathlib import Path

# Import custom components
from components.sidebar_left import render_left_sidebar
from components.sidebar_right import render_right_sidebar
from components.chat_interface import render_chat_interface
from components.data_manager import DataManager
from components.model_manager import ModelManager
from utils.session_state import initialize_session_state
from utils.file_handler import FileHandler

# Page configuration
st.set_page_config(
    page_title="EDA Agent - Robust Data Analysis",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for three-pane layout with vertical dividers
st.markdown("""
<style>
    /* Hide default streamlit elements */
    .stDeployButton {display:none;}
    footer {visibility: hidden;}
    .stDecoration {display:none;}
    
    /* Main container styling */
    .main .block-container {
        padding-top: 1rem;
        padding-bottom: 0rem;
        max-width: 100%;
    }
    
    /* Three-pane layout */
    .main-container {
        display: flex;
        height: calc(100vh - 2rem);
        gap: 0;
    }
    
    .left-pane {
        width: 20%;
        background-color: #f8f9fa;
        border-right: 2px solid #dee2e6;
        padding: 1rem;
        overflow-y: auto;
        height: 100%;
        position: relative;
    }
    
    .center-pane {
        width: 60%;
        padding: 1rem;
        display: flex;
        flex-direction: column;
        height: 100%;
        background-color: white;
        border-right: 2px solid #dee2e6;
    }
    
    .right-pane {
        width: 20%;
        background-color: #f8f9fa;
        padding: 1rem;
        overflow-y: auto;
        height: 100%;
        position: relative;
    }
    
    /* Scrollable chat container */
    .chat-container {
        flex: 1;
        overflow-y: auto;
        margin-bottom: 1rem;
        padding-right: 0.5rem;
        max-height: calc(100vh - 300px);
    }
    
    /* Custom scrollbar */
    .chat-container::-webkit-scrollbar {
        width: 6px;
    }
    
    .chat-container::-webkit-scrollbar-track {
        background: #f1f1f1;
        border-radius: 3px;
    }
    
    .chat-container::-webkit-scrollbar-thumb {
        background: #c1c1c1;
        border-radius: 3px;
    }
    
    .chat-container::-webkit-scrollbar-thumb:hover {
        background: #a8a8a8;
    }
    
    /* Left and right pane scrollbars */
    .left-pane::-webkit-scrollbar,
    .right-pane::-webkit-scrollbar {
        width: 6px;
    }
    
    .left-pane::-webkit-scrollbar-track,
    .right-pane::-webkit-scrollbar-track {
        background: #f1f1f1;
        border-radius: 3px;
    }
    
    .left-pane::-webkit-scrollbar-thumb,
    .right-pane::-webkit-scrollbar-thumb {
        background: #c1c1c1;
        border-radius: 3px;
    }
    
    /* Chat input area - sticky at bottom */
    .chat-input-container {
        position: sticky;
        bottom: 0;
        background: white;
        padding: 1rem 0;
        border-top: 1px solid #dee2e6;
        margin-top: auto;
    }
    
    /* Message styling */
    .message-user {
        background-color: #e3f2fd;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
        margin-left: 2rem;
        border-left: 4px solid #2196f3;
    }
    
    .message-assistant {
        background-color: #f5f5f5;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
        margin-right: 2rem;
        border-left: 4px solid #4caf50;
    }
    
    /* Tool call and thinking indicators */
    .tool-call-indicator {
        background-color: #fff3cd;
        border: 1px solid #ffeaa7;
        padding: 0.5rem;
        border-radius: 5px;
        margin: 0.25rem 0;
        font-size: 0.9em;
        color: #856404;
    }
    
    .thinking-indicator {
        background-color: #d1ecf1;
        border: 1px solid #bee5eb;
        padding: 0.5rem;
        border-radius: 5px;
        margin: 0.25rem 0;
        font-size: 0.9em;
        color: #0c5460;
    }
    
    /* Sidebar items */
    .folder-item, .chat-item {
        padding: 0.75rem;
        margin: 0.25rem 0;
        border-radius: 8px;
        cursor: pointer;
        border: 1px solid #dee2e6;
        background-color: white;
        transition: all 0.2s ease;
    }
    
    .folder-item:hover, .chat-item:hover {
        background-color: #e9ecef;
        transform: translateX(2px);
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    
    .active-chat {
        background-color: #007bff !important;
        color: white !important;
        border-color: #0056b3 !important;
    }
    
    /* Metric highlighting */
    .metric-highlight {
        font-weight: bold;
        color: #007bff;
        font-size: 1.1em;
        background-color: #e3f2fd;
        padding: 0.2rem 0.4rem;
        border-radius: 4px;
    }
    
    /* Buttons */
    .add-button {
        background-color: #28a745;
        color: white;
        border: none;
        padding: 0.5rem 1rem;
        border-radius: 5px;
        cursor: pointer;
        margin: 0.25rem;
        transition: background-color 0.2s ease;
    }
    
    .add-button:hover {
        background-color: #218838;
    }
    
    /* Section headers */
    .section-header {
        font-weight: bold;
        color: #495057;
        border-bottom: 2px solid #dee2e6;
        padding-bottom: 0.5rem;
        margin-bottom: 1rem;
        font-size: 1.1em;
    }
    
    /* Vertical divider effect */
    .left-pane::after {
        content: '';
        position: absolute;
        right: 0;
        top: 0;
        bottom: 0;
        width: 2px;
        background: linear-gradient(to bottom, transparent, #dee2e6 20%, #dee2e6 80%, transparent);
    }
    
    .center-pane::after {
        content: '';
        position: absolute;
        right: 0;
        top: 0;
        bottom: 0;
        width: 2px;
        background: linear-gradient(to bottom, transparent, #dee2e6 20%, #dee2e6 80%, transparent);
    }
    
    /* Welcome screen styling */
    .welcome-container {
        display: flex;
        align-items: center;
        justify-content: center;
        height: 100%;
        text-align: center;
        padding: 2rem;
    }
    
    /* Responsive design */
    @media (max-width: 768px) {
        .left-pane, .right-pane {
            width: 15%;
        }
        .center-pane {
            width: 70%;
        }
    }
</style>
""", unsafe_allow_html=True)

def main():
    """Main application function"""
    
    # Initialize session state
    initialize_session_state()
    
    # Initialize managers
    if 'data_manager' not in st.session_state:
        st.session_state.data_manager = DataManager()
    
    if 'model_manager' not in st.session_state:
        st.session_state.model_manager = ModelManager()
    
    if 'file_handler' not in st.session_state:
        st.session_state.file_handler = FileHandler()
    
    # Create main container with three-pane layout
    st.markdown('<div class="main-container">', unsafe_allow_html=True)
    
    # Create three-column layout
    col1, col2, col3 = st.columns([2, 6, 2], gap="small")
    
    # Left Sidebar - Chat History and Folders
    with col1:
        st.markdown('<div class="left-pane">', unsafe_allow_html=True)
        st.markdown('<div class="section-header">💬 Chats & Folders</div>', unsafe_allow_html=True)
        render_left_sidebar()
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Center - Main Chat Interface
    with col2:
        st.markdown('<div class="center-pane">', unsafe_allow_html=True)
        render_chat_interface()
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Right Sidebar - Settings and Configurations
    with col3:
        st.markdown('<div class="right-pane">', unsafe_allow_html=True)
        st.markdown('<div class="section-header">⚙️ Settings & Tools</div>', unsafe_allow_html=True)
        render_right_sidebar()
        st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

if __name__ == "__main__":
    main()
