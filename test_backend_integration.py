#!/usr/bin/env python3
"""
Simple backend integration test for EDA Agent
Tests the connection between Streamlit frontend and Bedrock backend
"""

import sys
import os
import boto3
from botocore.config import Config
import json
from typing import Dict, Any, Optional

def test_aws_credentials():
    """Test if AWS credentials are properly configured"""
    try:
        # Try to create a session
        session = boto3.Session()
        credentials = session.get_credentials()
        
        if credentials is None:
            print("❌ No AWS credentials found")
            return False
        
        print("✅ AWS credentials found")
        print(f"   Access Key: {credentials.access_key[:8]}...")
        
        # Test if we can access AWS services
        sts = session.client('sts')
        identity = sts.get_caller_identity()
        print(f"   Account: {identity.get('Account')}")
        print(f"   User/Role: {identity.get('Arn')}")
        
        return True
        
    except Exception as e:
        print(f"❌ AWS credentials error: {str(e)}")
        return False

def test_bedrock_access():
    """Test if Bedrock service is accessible"""
    try:
        # Configure Bedrock client
        config = Config(
            region_name='us-east-1',
            retries={'max_attempts': 3, 'mode': 'adaptive'}
        )
        
        bedrock = boto3.client('bedrock', config=config)
        
        # List available models
        response = bedrock.list_foundation_models()
        models = response.get('modelSummaries', [])
        
        print(f"✅ Bedrock accessible - Found {len(models)} models")
        
        # Show some available models
        claude_models = [m for m in models if 'claude' in m['modelId'].lower()]
        if claude_models:
            print("   Available Claude models:")
            for model in claude_models[:3]:  # Show first 3
                print(f"     - {model['modelId']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Bedrock access error: {str(e)}")
        return False

def test_bedrock_runtime():
    """Test if Bedrock Runtime is working"""
    try:
        config = Config(
            region_name='us-east-1',
            retries={'max_attempts': 3, 'mode': 'adaptive'}
        )
        
        bedrock_runtime = boto3.client('bedrock-runtime', config=config)
        
        # Test with a simple Claude model
        model_id = "anthropic.claude-3-haiku-20240307-v1:0"
        
        # Prepare the request
        body = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 100,
            "messages": [
                {
                    "role": "user",
                    "content": "Hello! Can you respond with just 'Backend integration test successful'?"
                }
            ]
        }
        
        response = bedrock_runtime.invoke_model(
            modelId=model_id,
            body=json.dumps(body),
            contentType='application/json'
        )
        
        response_body = json.loads(response['body'].read())
        content = response_body['content'][0]['text']
        
        print("✅ Bedrock Runtime working")
        print(f"   Test response: {content[:100]}...")
        
        return True
        
    except Exception as e:
        print(f"❌ Bedrock Runtime error: {str(e)}")
        return False

def test_streamlit_imports():
    """Test if all required Streamlit components can be imported"""
    try:
        import streamlit as st
        print("✅ Streamlit imported successfully")
        
        # Test component imports
        from components.sidebar_left import render_left_sidebar
        from components.sidebar_right import render_right_sidebar
        from components.chat_interface import render_chat_interface
        from components.data_manager import DataManager
        from components.model_manager import ModelManager
        from utils.session_state import initialize_session_state
        from utils.file_handler import FileHandler
        
        print("✅ All custom components imported successfully")
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {str(e)}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {str(e)}")
        return False

def test_data_directories():
    """Test if required directories exist"""
    directories = [
        './uploads',
        './data',
        './temp',
        './exports',
        './components',
        './utils'
    ]
    
    all_good = True
    for directory in directories:
        if os.path.exists(directory):
            print(f"✅ Directory exists: {directory}")
        else:
            print(f"❌ Directory missing: {directory}")
            all_good = False
    
    return all_good

def main():
    """Run all integration tests"""
    print("🔍 EDA Agent Backend Integration Test")
    print("=" * 50)
    
    tests = [
        ("AWS Credentials", test_aws_credentials),
        ("Bedrock Access", test_bedrock_access),
        ("Bedrock Runtime", test_bedrock_runtime),
        ("Streamlit Imports", test_streamlit_imports),
        ("Data Directories", test_data_directories)
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        print(f"\n🧪 Testing {test_name}...")
        try:
            results[test_name] = test_func()
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {str(e)}")
            results[test_name] = False
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 Test Summary:")
    
    passed = sum(results.values())
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"   {test_name}: {status}")
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Backend integration is working correctly.")
        return 0
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
