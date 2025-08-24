import streamlit as st
import uuid
from datetime import datetime
from typing import Dict, List, Any
import json

def render_left_sidebar():
    """Render the left sidebar with chat history and folder management"""
    
    st.markdown("### 💬 Chat Management")
    
    # New Chat Button
    if st.button("➕ New Chat", key="new_chat_btn", use_container_width=True):
        create_new_chat()
    
    st.markdown("---")
    
    # Folder Management Section
    st.markdown("### 📁 Folders")
    
    # Create New Folder
    with st.expander("Create New Folder", expanded=False):
        folder_name = st.text_input("Folder Name", key="new_folder_name")
        if st.button("Create Folder", key="create_folder_btn"):
            if folder_name:
                create_new_folder(folder_name)
                st.success(f"Folder '{folder_name}' created!")
                st.rerun()
    
    # Display Folders and Chats
    render_folder_tree()
    
    st.markdown("---")
    
    # Chat History (ungrouped chats)
    st.markdown("### 📝 Recent Chats")
    render_ungrouped_chats()

def create_new_chat():
    """Create a new chat session"""
    chat_id = str(uuid.uuid4())
    chat_data = {
        'id': chat_id,
        'title': f"Chat {len(st.session_state.chats) + 1}",
        'created_at': datetime.now().isoformat(),
        'messages': [],
        'folder_id': None
    }
    
    st.session_state.chats[chat_id] = chat_data
    st.session_state.current_chat_id = chat_id
    st.rerun()

def create_new_folder(folder_name: str):
    """Create a new folder for organizing chats"""
    folder_id = str(uuid.uuid4())
    folder_data = {
        'id': folder_id,
        'name': folder_name,
        'created_at': datetime.now().isoformat(),
        'chat_ids': []
    }
    
    st.session_state.folders[folder_id] = folder_data

def render_folder_tree():
    """Render the folder tree with drag-and-drop functionality"""
    
    for folder_id, folder_data in st.session_state.folders.items():
        with st.container():
            # Folder header
            col1, col2 = st.columns([4, 1])
            
            with col1:
                folder_expanded = st.checkbox(
                    f"📁 {folder_data['name']}", 
                    key=f"folder_{folder_id}",
                    value=st.session_state.get(f"folder_expanded_{folder_id}", False)
                )
                st.session_state[f"folder_expanded_{folder_id}"] = folder_expanded
            
            with col2:
                if st.button("🗑️", key=f"delete_folder_{folder_id}", help="Delete folder"):
                    delete_folder(folder_id)
                    st.rerun()
            
            # Show chats in folder if expanded
            if folder_expanded:
                folder_chats = [
                    st.session_state.chats[chat_id] 
                    for chat_id in folder_data['chat_ids'] 
                    if chat_id in st.session_state.chats
                ]
                
                for chat in folder_chats:
                    render_chat_item(chat, in_folder=True, folder_id=folder_id)
                
                # Drop zone for adding chats to folder
                st.markdown(
                    f'<div style="border: 2px dashed #ccc; padding: 10px; text-align: center; margin: 5px 0;">'
                    f'Drop chats here or use move button</div>',
                    unsafe_allow_html=True
                )

def render_ungrouped_chats():
    """Render chats that are not in any folder"""
    ungrouped_chats = [
        chat for chat in st.session_state.chats.values()
        if chat['folder_id'] is None
    ]
    
    # Sort by creation date (newest first)
    ungrouped_chats.sort(key=lambda x: x['created_at'], reverse=True)
    
    for chat in ungrouped_chats[:10]:  # Show last 10 chats
        render_chat_item(chat, in_folder=False)

def render_chat_item(chat: Dict[str, Any], in_folder: bool = False, folder_id: str = None):
    """Render individual chat item"""
    
    is_active = st.session_state.current_chat_id == chat['id']
    
    # Chat item container
    with st.container():
        col1, col2, col3 = st.columns([6, 1, 1])
        
        with col1:
            # Chat title (clickable)
            if st.button(
                chat['title'], 
                key=f"chat_{chat['id']}", 
                use_container_width=True,
                type="primary" if is_active else "secondary"
            ):
                st.session_state.current_chat_id = chat['id']
                st.rerun()
        
        with col2:
            # Move to folder button (if not in folder)
            if not in_folder:
                if st.button("📁", key=f"move_{chat['id']}", help="Move to folder"):
                    show_move_to_folder_dialog(chat['id'])
        
        with col3:
            # Delete chat button
            if st.button("🗑️", key=f"delete_chat_{chat['id']}", help="Delete chat"):
                delete_chat(chat['id'])
                st.rerun()
        
        # Show message count and last activity
        message_count = len(chat['messages'])
        last_activity = datetime.fromisoformat(chat['created_at']).strftime("%m/%d %H:%M")
        
        st.caption(f"{message_count} messages • {last_activity}")

def show_move_to_folder_dialog(chat_id: str):
    """Show dialog to move chat to a folder"""
    if st.session_state.folders:
        folder_options = {
            folder_data['name']: folder_id 
            for folder_id, folder_data in st.session_state.folders.items()
        }
        
        selected_folder = st.selectbox(
            "Select folder:",
            options=list(folder_options.keys()),
            key=f"move_folder_select_{chat_id}"
        )
        
        if st.button("Move", key=f"confirm_move_{chat_id}"):
            move_chat_to_folder(chat_id, folder_options[selected_folder])
            st.success(f"Chat moved to {selected_folder}")
            st.rerun()
    else:
        st.info("No folders available. Create a folder first.")

def move_chat_to_folder(chat_id: str, folder_id: str):
    """Move a chat to a specific folder"""
    # Remove from current folder if any
    current_folder_id = st.session_state.chats[chat_id].get('folder_id')
    if current_folder_id and current_folder_id in st.session_state.folders:
        st.session_state.folders[current_folder_id]['chat_ids'].remove(chat_id)
    
    # Add to new folder
    st.session_state.folders[folder_id]['chat_ids'].append(chat_id)
    st.session_state.chats[chat_id]['folder_id'] = folder_id

def delete_chat(chat_id: str):
    """Delete a chat"""
    # Remove from folder if in one
    chat = st.session_state.chats[chat_id]
    if chat.get('folder_id') and chat['folder_id'] in st.session_state.folders:
        st.session_state.folders[chat['folder_id']]['chat_ids'].remove(chat_id)
    
    # Delete the chat
    del st.session_state.chats[chat_id]
    
    # If this was the current chat, switch to another or create new
    if st.session_state.current_chat_id == chat_id:
        if st.session_state.chats:
            st.session_state.current_chat_id = list(st.session_state.chats.keys())[0]
        else:
            create_new_chat()

def delete_folder(folder_id: str):
    """Delete a folder and move its chats to ungrouped"""
    folder = st.session_state.folders[folder_id]
    
    # Move all chats in folder to ungrouped
    for chat_id in folder['chat_ids']:
        if chat_id in st.session_state.chats:
            st.session_state.chats[chat_id]['folder_id'] = None
    
    # Delete the folder
    del st.session_state.folders[folder_id]
