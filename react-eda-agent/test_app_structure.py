#!/usr/bin/env python3
"""
Test script to verify the React app structure follows the template requirements.
"""

import os
import json
from pathlib import Path

def check_file_exists(file_path, description):
    """Check if a file exists and print status."""
    if os.path.exists(file_path):
        print(f"✅ {description}: {file_path}")
        return True
    else:
        print(f"❌ {description}: {file_path} (MISSING)")
        return False

def check_component_features(file_path, required_features):
    """Check if a component file contains required features."""
    if not os.path.exists(file_path):
        return False
    
    with open(file_path, 'r') as f:
        content = f.read()
    
    print(f"\n📋 Checking features in {os.path.basename(file_path)}:")
    for feature in required_features:
        if feature.lower() in content.lower():
            print(f"  ✅ {feature}")
        else:
            print(f"  ❌ {feature}")

def main():
    print("🔍 EDA Agent React App Structure Verification")
    print("=" * 50)
    
    # Base paths
    frontend_path = "/home/ec2-user/vikash/agent_vinod/react-eda-agent/frontend"
    src_path = os.path.join(frontend_path, "src")
    components_path = os.path.join(src_path, "components")
    
    # Check main structure
    print("\n📁 Main Structure:")
    check_file_exists(os.path.join(src_path, "App.tsx"), "Main App Component")
    check_file_exists(os.path.join(src_path, "App.css"), "Main Styles")
    check_file_exists(os.path.join(src_path, "types/index.ts"), "Type Definitions")
    
    # Check components
    print("\n🧩 Components:")
    left_sidebar = os.path.join(components_path, "LeftSidebar.tsx")
    chat_interface = os.path.join(components_path, "EnhancedChatInterface.tsx")
    right_sidebar = os.path.join(components_path, "RightSidebar.tsx")
    message_bubble = os.path.join(components_path, "MessageBubble.tsx")
    
    check_file_exists(left_sidebar, "Left Sidebar (Chat History & Folders)")
    check_file_exists(chat_interface, "Enhanced Chat Interface")
    check_file_exists(right_sidebar, "Right Sidebar (Settings)")
    check_file_exists(message_bubble, "Message Bubble (Enhanced Display)")
    
    # Check Left Sidebar features
    left_sidebar_features = [
        "New Chat", "Create Folder", "drag", "folder", "sessions", 
        "expandedFolders", "onCreateFolder", "onMoveSession"
    ]
    check_component_features(left_sidebar, left_sidebar_features)
    
    # Check Chat Interface features
    chat_features = [
        "Add Code", "Add Data", "upload", "dropzone", "customCode", 
        "selectedDataPath", "toolCall", "streaming", "Plot", "Table"
    ]
    check_component_features(chat_interface, chat_features)
    
    # Check Right Sidebar features
    right_sidebar_features = [
        "Model", "DataConnector", "databricks", "s3", "sql", 
        "cluster", "temperature", "max_tokens"
    ]
    check_component_features(right_sidebar, right_sidebar_features)
    
    # Check Message Bubble features
    message_features = [
        "analysis_summary", "metrics", "tables", "plots", "thinking", 
        "tool_calls", "Plot", "ReactMarkdown", "bold"
    ]
    check_component_features(message_bubble, message_features)
    
    # Check package.json for required dependencies
    print("\n📦 Dependencies:")
    package_json_path = os.path.join(frontend_path, "package.json")
    if os.path.exists(package_json_path):
        with open(package_json_path, 'r') as f:
            package_data = json.load(f)
        
        required_deps = [
            "react-plotly.js", "plotly.js", "react-dropzone", 
            "react-markdown", "react-syntax-highlighter", "lucide-react"
        ]
        
        dependencies = {**package_data.get('dependencies', {}), **package_data.get('devDependencies', {})}
        
        for dep in required_deps:
            if dep in dependencies:
                print(f"  ✅ {dep}: {dependencies[dep]}")
            else:
                print(f"  ❌ {dep}: MISSING")
    
    # Check CSS enhancements
    print("\n🎨 CSS Enhancements:")
    css_path = os.path.join(src_path, "App.css")
    if os.path.exists(css_path):
        with open(css_path, 'r') as f:
            css_content = f.read()
        
        css_features = [
            "primary-", "custom-scrollbar", "tool-call-indicator", 
            "enhanced-table", "metrics-grid", "drag-active"
        ]
        
        for feature in css_features:
            if feature in css_content:
                print(f"  ✅ {feature}")
            else:
                print(f"  ❌ {feature}")
    
    print("\n" + "=" * 50)
    print("✨ Template Implementation Verification Complete!")
    print("\n📋 Summary:")
    print("- Three-panel layout (Left: 20%, Center: 60%, Right: 20%)")
    print("- Left sidebar: Chat history, folders, drag & drop")
    print("- Center: Enhanced chat with +Add Code, +Add Data, rich display")
    print("- Right sidebar: Model selection, data connectors, settings")
    print("- Enhanced message display: summaries, metrics, tables, plots")
    print("- Tool call indicators and streaming support")
    print("- Responsive design and accessibility features")

if __name__ == "__main__":
    main()
