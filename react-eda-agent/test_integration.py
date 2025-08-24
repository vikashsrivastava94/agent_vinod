#!/usr/bin/env python3
"""
Test script to verify React + FastAPI + Deep Agents integration
"""

import sys
import os
import requests
import json
import time
from pathlib import Path

# Add the deep agent framework to the path
sys.path.append('/home/ec2-user/vikash/agent_vinod/deepagents-framework')

def test_backend_imports():
    """Test if backend can import deep agents framework"""
    try:
        # Add the path first
        sys.path.append('/home/ec2-user/vikash/agent_vinod/deepagents-framework')
        
        from deepagents.graph import create_deep_agent
        from deepagents.model import get_bedrock_model
        from deepagents.tools import python_repl, read_file
        print("✅ Deep Agents framework imports successful")
        return True
    except ImportError as e:
        print(f"❌ Deep Agents import failed: {e}")
        return False

def test_backend_startup():
    """Test if FastAPI backend can start"""
    try:
        # Add the path first
        sys.path.append('/home/ec2-user/vikash/agent_vinod/deepagents-framework')
        
        # Import the main app
        sys.path.append('/home/ec2-user/vikash/agent_vinod/react-eda-agent/backend')
        from main import app, create_eda_agent, ModelConfig
        
        print("✅ FastAPI app imports successful")
        
        # Test agent creation
        model_config = ModelConfig(model_name="anthropic.claude-3-haiku-20240307-v1:0")
        agent = create_eda_agent(model_config)
        print("✅ EDA agent creation successful")
        
        return True
    except Exception as e:
        print(f"❌ Backend startup test failed: {e}")
        return False

def test_api_endpoints():
    """Test API endpoints if server is running"""
    base_url = "http://localhost:8000"
    
    try:
        # Test health endpoint
        response = requests.get(f"{base_url}/health", timeout=5)
        if response.status_code == 200:
            print("✅ Health endpoint working")
            
            # Test models endpoint
            response = requests.get(f"{base_url}/models", timeout=10)
            if response.status_code == 200:
                models = response.json().get("models", [])
                print(f"✅ Models endpoint working - {len(models)} models available")
                
                # Test session creation
                response = requests.post(f"{base_url}/sessions", timeout=10)
                if response.status_code == 200:
                    session_data = response.json()
                    session_id = session_data["session_id"]
                    print(f"✅ Session creation working - ID: {session_id[:8]}...")
                    
                    return True
                else:
                    print(f"❌ Session creation failed: {response.status_code}")
            else:
                print(f"❌ Models endpoint failed: {response.status_code}")
        else:
            print(f"❌ Health endpoint failed: {response.status_code}")
            
    except requests.exceptions.RequestException as e:
        print(f"⚠️  API endpoints not accessible (server not running): {e}")
        return False
    
    return False

def test_frontend_structure():
    """Test if frontend structure is correct"""
    frontend_dir = Path("/home/ec2-user/vikash/agent_vinod/react-eda-agent/frontend")
    
    required_files = [
        "package.json",
        "src/App.tsx",
        "src/components/Sidebar.tsx",
        "src/components/ChatInterface.tsx",
        "src/components/MessageBubble.tsx",
        "src/components/SettingsPanel.tsx",
        "src/services/api.ts",
        "src/types/index.ts"
    ]
    
    all_good = True
    for file_path in required_files:
        full_path = frontend_dir / file_path
        if full_path.exists():
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path} missing")
            all_good = False
    
    return all_good

def main():
    """Run all integration tests"""
    print("🧪 React + FastAPI + Deep Agents Integration Test")
    print("=" * 60)
    
    tests = [
        ("Backend Imports", test_backend_imports),
        ("Backend Startup", test_backend_startup),
        ("Frontend Structure", test_frontend_structure),
        ("API Endpoints", test_api_endpoints),
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        print(f"\n🔍 Testing {test_name}...")
        try:
            results[test_name] = test_func()
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {str(e)}")
            results[test_name] = False
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 Integration Test Summary:")
    
    passed = sum(results.values())
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"   {test_name}: {status}")
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! React + FastAPI integration is ready!")
        print("\n🚀 To start the application:")
        print("   python start_app.py")
        print("\n📱 Frontend will be available at: http://localhost:3000")
        print("🔧 Backend API will be available at: http://localhost:8000")
        return 0
    else:
        print("\n⚠️  Some tests failed. Please check the errors above.")
        if results.get("API Endpoints") == False:
            print("\n💡 Note: API endpoint test fails if server is not running.")
            print("   This is expected if you haven't started the server yet.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
