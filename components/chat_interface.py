import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import json
import base64
from typing import Dict, List, Any, Optional
import uuid
import time

def render_chat_interface():
    """Render the main chat interface"""
    
    # Get current chat
    current_chat = get_current_chat()
    
    if not current_chat:
        render_welcome_screen()
        return
    
    # Chat header
    render_chat_header(current_chat)
    
    # Chat messages container - scrollable
    st.markdown('<div class="chat-container">', unsafe_allow_html=True)
    render_chat_messages(current_chat)
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Chat input at bottom - sticky
    st.markdown('<div class="chat-input-container">', unsafe_allow_html=True)
    render_chat_input()
    st.markdown('</div>', unsafe_allow_html=True)

def get_current_chat():
    """Get the current active chat"""
    if not st.session_state.current_chat_id:
        return None
    
    return st.session_state.chats.get(st.session_state.current_chat_id)

def render_welcome_screen():
    """Render welcome screen when no chat is selected"""
    
    st.markdown("""
    <div class="welcome-container">
        <div>
            <h1 style="color: #007bff; margin-bottom: 1rem;">🔍 EDA Agent</h1>
            <h3 style="color: #495057; margin-bottom: 2rem;">Robust Data Analysis Assistant</h3>
            <p style="color: #6c757d; font-size: 1.1em; margin-bottom: 2rem;">
                Welcome to your intelligent data analysis companion. Start by creating a new chat or selecting an existing one from the sidebar.
            </p>
            
            <div style="margin: 2rem 0;">
                <h4 style="color: #495057; margin-bottom: 1rem;">What I can help you with:</h4>
                <div style="text-align: left; display: inline-block; background-color: #f8f9fa; padding: 1.5rem; border-radius: 10px; border-left: 4px solid #007bff;">
                    <ul style="margin: 0; padding-left: 1.5rem; color: #495057;">
                        <li style="margin-bottom: 0.5rem;">📊 Exploratory Data Analysis</li>
                        <li style="margin-bottom: 0.5rem;">📈 Data Visualization</li>
                        <li style="margin-bottom: 0.5rem;">🔍 Statistical Analysis</li>
                        <li style="margin-bottom: 0.5rem;">🧹 Data Cleaning & Preprocessing</li>
                        <li style="margin-bottom: 0.5rem;">🤖 Machine Learning Insights</li>
                        <li style="margin-bottom: 0.5rem;">📋 Report Generation</li>
                    </ul>
                </div>
            </div>
            
            <div style="margin-top: 2rem;">
                <p style="color: #6c757d; font-style: italic;">
                    💡 Tip: Upload your data files or connect to your data sources to get started!
                </p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

def render_chat_header(chat: Dict[str, Any]):
    """Render chat header with title and options"""
    
    col1, col2, col3 = st.columns([6, 2, 2])
    
    with col1:
        # Editable chat title
        new_title = st.text_input(
            "Chat Title",
            value=chat['title'],
            key=f"chat_title_{chat['id']}",
            label_visibility="collapsed"
        )
        
        if new_title != chat['title']:
            chat['title'] = new_title
    
    with col2:
        # Export chat button
        if st.button("📤 Export", key="export_chat"):
            export_chat(chat)
    
    with col3:
        # Clear chat button
        if st.button("🗑️ Clear", key="clear_chat"):
            clear_chat(chat['id'])

def render_chat_messages(chat: Dict[str, Any]):
    """Render all messages in the chat"""
    
    messages = chat.get('messages', [])
    
    if not messages:
        st.info("Start the conversation by asking a question or uploading data!")
        return
    
    # Create scrollable container for messages
    with st.container():
        for i, message in enumerate(messages):
            render_message(message, i)

def render_message(message: Dict[str, Any], index: int):
    """Render individual message"""
    
    role = message['role']
    content = message['content']
    timestamp = message.get('timestamp', datetime.now().isoformat())
    
    # Format timestamp
    time_str = datetime.fromisoformat(timestamp).strftime("%H:%M")
    
    if role == 'user':
        render_user_message(content, time_str, index)
    else:
        render_assistant_message(content, time_str, index)

def render_user_message(content: str, timestamp: str, index: int):
    """Render user message"""
    
    st.markdown(f"""
    <div class="message-user">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem;">
            <strong>You</strong>
            <small style="color: #666;">{timestamp}</small>
        </div>
        <div>{content}</div>
    </div>
    """, unsafe_allow_html=True)

def render_assistant_message(content: Dict[str, Any], timestamp: str, index: int):
    """Render assistant message with rich content"""
    
    st.markdown(f"""
    <div class="message-assistant">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem;">
            <strong>🤖 EDA Agent</strong>
            <small style="color: #666;">{timestamp}</small>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Show thinking process if available
    if content.get('thinking'):
        render_thinking_process(content['thinking'])
    
    # Show tool calls if available
    if content.get('tool_calls'):
        render_tool_calls(content['tool_calls'])
    
    # Main response text
    if content.get('text'):
        render_response_text(content['text'])
    
    # Show data tables
    if content.get('tables'):
        render_data_tables(content['tables'])
    
    # Show plots
    if content.get('plots'):
        render_plots(content['plots'])
    
    # Show code
    if content.get('code'):
        render_code_blocks(content['code'])
    
    # Show metrics
    if content.get('metrics'):
        render_metrics(content['metrics'])

def render_thinking_process(thinking: str):
    """Render agent thinking process"""
    
    with st.expander("🧠 Agent Thinking", expanded=False):
        st.markdown(f"""
        <div class="thinking-indicator">
            {thinking}
        </div>
        """, unsafe_allow_html=True)

def render_tool_calls(tool_calls: List[Dict[str, Any]]):
    """Render tool calls made by the agent"""
    
    with st.expander("🔧 Tool Calls", expanded=False):
        for tool_call in tool_calls:
            st.markdown(f"""
            <div class="tool-call-indicator">
                <strong>{tool_call['name']}</strong>: {tool_call.get('description', 'Executing...')}
            </div>
            """, unsafe_allow_html=True)

def render_response_text(text: str):
    """Render response text with metric highlighting"""
    
    # Process text to highlight metrics (numbers in bold)
    import re
    
    # Pattern to match numbers (including percentages, decimals, etc.)
    number_pattern = r'\b\d+(?:\.\d+)?(?:%|\s*(?:million|billion|thousand|k|M|B))?\b'
    
    highlighted_text = re.sub(
        number_pattern,
        r'<span class="metric-highlight">\g<0></span>',
        text
    )
    
    st.markdown(highlighted_text, unsafe_allow_html=True)

def render_data_tables(tables: List[Dict[str, Any]]):
    """Render data tables"""
    
    for table_data in tables:
        st.markdown(f"**{table_data.get('title', 'Data Table')}**")
        
        # Convert to DataFrame if not already
        if isinstance(table_data['data'], dict):
            df = pd.DataFrame(table_data['data'])
        else:
            df = table_data['data']
        
        st.dataframe(df, use_container_width=True)

def render_plots(plots: List[Dict[str, Any]]):
    """Render plots and visualizations"""
    
    for plot_data in plots:
        st.markdown(f"**{plot_data.get('title', 'Visualization')}**")
        
        # Render different plot types
        plot_type = plot_data.get('type', 'plotly')
        
        if plot_type == 'plotly':
            st.plotly_chart(plot_data['figure'], use_container_width=True)
        elif plot_type == 'matplotlib':
            st.pyplot(plot_data['figure'])
        else:
            st.image(plot_data['image'])

def render_code_blocks(code_blocks: List[Dict[str, Any]]):
    """Render code blocks"""
    
    for code_block in code_blocks:
        language = code_block.get('language', 'python')
        code = code_block['code']
        
        st.markdown(f"**{code_block.get('title', 'Generated Code')}**")
        st.code(code, language=language)

def render_metrics(metrics: List[Dict[str, Any]]):
    """Render key metrics"""
    
    cols = st.columns(len(metrics))
    
    for i, metric in enumerate(metrics):
        with cols[i]:
            st.metric(
                label=metric['label'],
                value=metric['value'],
                delta=metric.get('delta')
            )

def render_chat_input():
    """Render chat input area with file upload and options"""
    
    st.markdown("---")
    
    # Input options row
    col1, col2, col3, col4 = st.columns([2, 2, 2, 4])
    
    with col1:
        if st.button("➕ Add Code", key="add_code_btn", use_container_width=True):
            show_code_input_dialog()
    
    with col2:
        if st.button("📊 Add Data", key="add_data_btn", use_container_width=True):
            show_data_input_dialog()
    
    with col3:
        uploaded_file = st.file_uploader(
            "Upload File",
            type=['csv', 'xlsx', 'json', 'parquet'],
            key="file_uploader",
            label_visibility="collapsed"
        )
        
        if uploaded_file:
            handle_file_upload(uploaded_file)
    
    # Check if we need to clear the input
    input_value = ""
    if hasattr(st.session_state, 'clear_input') and st.session_state.clear_input:
        st.session_state.clear_input = False
        input_value = ""
    
    # Main chat input
    user_input = st.text_area(
        "Ask me anything about your data...",
        key="chat_input",
        height=100,
        placeholder="e.g., 'Analyze the sales data and show trends by region'",
        value=input_value
    )
    
    # Send button
    col1, col2 = st.columns([8, 2])
    
    with col2:
        send_button = st.button("Send 📤", key="send_message", use_container_width=True)
    
    # Handle message sending
    if send_button and user_input.strip():
        send_message(user_input.strip())
        st.rerun()

def show_code_input_dialog():
    """Show dialog for adding code context"""
    
    with st.expander("Add Code Context", expanded=True):
        code_language = st.selectbox(
            "Language",
            options=["python", "sql", "r", "javascript"],
            key="code_language"
        )
        
        code_content = st.text_area(
            "Code",
            key="code_content",
            height=200,
            placeholder="Paste your code here..."
        )
        
        if st.button("Add Code to Context", key="add_code_context"):
            add_code_to_context(code_content, code_language)
            st.success("Code added to context!")

def show_data_input_dialog():
    """Show dialog for adding data context"""
    
    with st.expander("Add Data Context", expanded=True):
        data_option = st.radio(
            "Data Source",
            options=["File Path", "Upload File", "S3 Path", "Database Query"],
            key="data_source_option"
        )
        
        if data_option == "File Path":
            file_path = st.text_input(
                "File Path",
                key="data_file_path",
                placeholder="/path/to/your/data.csv"
            )
            
            if st.button("Add File Path", key="add_file_path"):
                add_data_path_to_context(file_path)
                st.success("File path added to context!")
        
        elif data_option == "S3 Path":
            s3_path = st.text_input(
                "S3 Path",
                key="data_s3_path",
                placeholder="s3://bucket/path/to/data.csv"
            )
            
            if st.button("Add S3 Path", key="add_s3_path"):
                add_data_path_to_context(s3_path)
                st.success("S3 path added to context!")

def handle_file_upload(uploaded_file):
    """Handle file upload"""
    
    try:
        # Save uploaded file
        file_path = save_uploaded_file(uploaded_file)
        
        # Add to context
        add_data_path_to_context(file_path)
        
        st.success(f"File '{uploaded_file.name}' uploaded successfully!")
        
    except Exception as e:
        st.error(f"Error uploading file: {str(e)}")

def send_message(message: str):
    """Send a message and get response from agent"""
    
    current_chat = get_current_chat()
    if not current_chat:
        return
    
    # Add user message
    user_message = {
        'role': 'user',
        'content': message,
        'timestamp': datetime.now().isoformat()
    }
    
    current_chat['messages'].append(user_message)
    
    # Get agent response (placeholder - implement actual agent logic)
    agent_response = get_agent_response(message, current_chat)
    
    # Add agent message
    assistant_message = {
        'role': 'assistant',
        'content': agent_response,
        'timestamp': datetime.now().isoformat()
    }
    
    current_chat['messages'].append(assistant_message)
    
    # Clear input by setting a flag to reset the widget
    st.session_state.clear_input = True

def get_agent_response(message: str, chat: Dict[str, Any]) -> Dict[str, Any]:
    """Get response from the EDA agent (placeholder implementation)"""
    
    # This is a placeholder - implement actual agent logic here
    return {
        'thinking': f"Analyzing the request: '{message}'",
        'tool_calls': [
            {'name': 'data_analyzer', 'description': 'Analyzing data patterns'},
            {'name': 'plot_generator', 'description': 'Creating visualizations'}
        ],
        'text': f"I understand you want to {message.lower()}. Let me analyze your data and provide insights.",
        'metrics': [
            {'label': 'Records Analyzed', 'value': '1,234', 'delta': '+56'},
            {'label': 'Features Found', 'value': '12', 'delta': None}
        ]
    }

def add_code_to_context(code: str, language: str):
    """Add code to current chat context"""
    
    if 'context' not in st.session_state:
        st.session_state.context = {}
    
    if 'code_blocks' not in st.session_state.context:
        st.session_state.context['code_blocks'] = []
    
    st.session_state.context['code_blocks'].append({
        'code': code,
        'language': language,
        'timestamp': datetime.now().isoformat()
    })

def add_data_path_to_context(path: str):
    """Add data path to current chat context"""
    
    if 'context' not in st.session_state:
        st.session_state.context = {}
    
    if 'data_paths' not in st.session_state.context:
        st.session_state.context['data_paths'] = []
    
    st.session_state.context['data_paths'].append({
        'path': path,
        'timestamp': datetime.now().isoformat()
    })

def save_uploaded_file(uploaded_file) -> str:
    """Save uploaded file and return path"""
    
    # Create uploads directory if it doesn't exist
    import os
    uploads_dir = "./uploads"
    os.makedirs(uploads_dir, exist_ok=True)
    
    # Save file
    file_path = os.path.join(uploads_dir, uploaded_file.name)
    
    with open(file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    
    return file_path

def export_chat(chat: Dict[str, Any]):
    """Export chat to JSON"""
    
    chat_json = json.dumps(chat, indent=2, default=str)
    
    st.download_button(
        label="Download Chat JSON",
        data=chat_json,
        file_name=f"chat_{chat['id']}.json",
        mime="application/json"
    )

def clear_chat(chat_id: str):
    """Clear all messages from a chat"""
    
    if chat_id in st.session_state.chats:
        st.session_state.chats[chat_id]['messages'] = []
        st.rerun()
