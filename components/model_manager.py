import streamlit as st
from typing import Dict, List, Any, Optional
import json
import requests
import boto3
from datetime import datetime

class ModelManager:
    """Manages AI model connections and interactions"""
    
    def __init__(self):
        self.bedrock_client = None
        self.openai_client = None
        self.current_model = None
        self.model_configs = {
            "claude-3-5-sonnet-20241022": {
                "provider": "bedrock",
                "model_id": "anthropic.claude-3-5-sonnet-20241022-v2:0",
                "max_tokens": 4000,
                "supports_streaming": True
            },
            "claude-4-sonnet": {
                "provider": "bedrock", 
                "model_id": "anthropic.claude-4-sonnet",
                "max_tokens": 4000,
                "supports_streaming": True
            },
            "claude-4-opus": {
                "provider": "bedrock",
                "model_id": "anthropic.claude-4-opus", 
                "max_tokens": 4000,
                "supports_streaming": True
            },
            "gpt-4o": {
                "provider": "openai",
                "model_id": "gpt-4o",
                "max_tokens": 4000,
                "supports_streaming": True
            },
            "gpt-o3-mini": {
                "provider": "openai",
                "model_id": "gpt-o3-mini",
                "max_tokens": 2000,
                "supports_streaming": True
            }
        }
    
    def initialize_bedrock(self, region: str = "us-east-1") -> bool:
        """Initialize Bedrock client"""
        
        try:
            self.bedrock_client = boto3.client(
                'bedrock-runtime',
                region_name=region
            )
            return True
            
        except Exception as e:
            st.error(f"Failed to initialize Bedrock: {str(e)}")
            return False
    
    def initialize_openai(self, api_key: str) -> bool:
        """Initialize OpenAI client"""
        
        try:
            import openai
            self.openai_client = openai.OpenAI(api_key=api_key)
            return True
            
        except Exception as e:
            st.error(f"Failed to initialize OpenAI: {str(e)}")
            return False
    
    def set_model(self, model_name: str) -> bool:
        """Set the current model"""
        
        if model_name not in self.model_configs:
            st.error(f"Unknown model: {model_name}")
            return False
        
        self.current_model = model_name
        
        # Initialize the appropriate client if not already done
        config = self.model_configs[model_name]
        
        if config["provider"] == "bedrock" and not self.bedrock_client:
            return self.initialize_bedrock()
        elif config["provider"] == "openai" and not self.openai_client:
            # OpenAI requires API key - should be set in settings
            api_key = st.session_state.get('openai_api_key')
            if not api_key:
                st.error("OpenAI API key not configured")
                return False
            return self.initialize_openai(api_key)
        
        return True
    
    def generate_response(
        self, 
        messages: List[Dict[str, str]], 
        stream: bool = False,
        **kwargs
    ) -> Dict[str, Any]:
        """Generate response from the current model"""
        
        if not self.current_model:
            raise ValueError("No model selected")
        
        config = self.model_configs[self.current_model]
        
        if config["provider"] == "bedrock":
            return self._generate_bedrock_response(messages, stream, **kwargs)
        elif config["provider"] == "openai":
            return self._generate_openai_response(messages, stream, **kwargs)
        else:
            raise ValueError(f"Unknown provider: {config['provider']}")
    
    def _generate_bedrock_response(
        self, 
        messages: List[Dict[str, str]], 
        stream: bool = False,
        **kwargs
    ) -> Dict[str, Any]:
        """Generate response using Bedrock"""
        
        if not self.bedrock_client:
            raise ValueError("Bedrock client not initialized")
        
        config = self.model_configs[self.current_model]
        
        # Prepare request body
        body = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": kwargs.get('max_tokens', config['max_tokens']),
            "temperature": kwargs.get('temperature', 0.7),
            "messages": messages
        }
        
        try:
            if stream:
                return self._stream_bedrock_response(body, config)
            else:
                response = self.bedrock_client.invoke_model(
                    modelId=config['model_id'],
                    body=json.dumps(body)
                )
                
                response_body = json.loads(response['body'].read())
                
                return {
                    'content': response_body['content'][0]['text'],
                    'usage': response_body.get('usage', {}),
                    'model': self.current_model
                }
                
        except Exception as e:
            st.error(f"Bedrock API error: {str(e)}")
            raise
    
    def _generate_openai_response(
        self, 
        messages: List[Dict[str, str]], 
        stream: bool = False,
        **kwargs
    ) -> Dict[str, Any]:
        """Generate response using OpenAI"""
        
        if not self.openai_client:
            raise ValueError("OpenAI client not initialized")
        
        config = self.model_configs[self.current_model]
        
        try:
            if stream:
                return self._stream_openai_response(messages, config, **kwargs)
            else:
                response = self.openai_client.chat.completions.create(
                    model=config['model_id'],
                    messages=messages,
                    max_tokens=kwargs.get('max_tokens', config['max_tokens']),
                    temperature=kwargs.get('temperature', 0.7)
                )
                
                return {
                    'content': response.choices[0].message.content,
                    'usage': response.usage.dict() if response.usage else {},
                    'model': self.current_model
                }
                
        except Exception as e:
            st.error(f"OpenAI API error: {str(e)}")
            raise
    
    def _stream_bedrock_response(self, body: Dict, config: Dict) -> Dict[str, Any]:
        """Stream response from Bedrock"""
        
        response = self.bedrock_client.invoke_model_with_response_stream(
            modelId=config['model_id'],
            body=json.dumps(body)
        )
        
        # This would need to be implemented with proper streaming handling
        # For now, return a placeholder
        return {
            'content': "Streaming response (not implemented)",
            'usage': {},
            'model': self.current_model,
            'streaming': True
        }
    
    def _stream_openai_response(
        self, 
        messages: List[Dict[str, str]], 
        config: Dict, 
        **kwargs
    ) -> Dict[str, Any]:
        """Stream response from OpenAI"""
        
        # This would need to be implemented with proper streaming handling
        # For now, return a placeholder
        return {
            'content': "Streaming response (not implemented)",
            'usage': {},
            'model': self.current_model,
            'streaming': True
        }
    
    def get_available_models(self) -> List[str]:
        """Get list of available models"""
        return list(self.model_configs.keys())
    
    def get_model_info(self, model_name: str) -> Optional[Dict[str, Any]]:
        """Get information about a specific model"""
        return self.model_configs.get(model_name)
    
    def estimate_tokens(self, text: str) -> int:
        """Estimate token count for text (rough approximation)"""
        # Rough estimation: ~4 characters per token
        return len(text) // 4
    
    def validate_model_access(self, model_name: str) -> bool:
        """Validate that we have access to the specified model"""
        
        if model_name not in self.model_configs:
            return False
        
        config = self.model_configs[model_name]
        
        try:
            if config["provider"] == "bedrock":
                if not self.bedrock_client:
                    self.initialize_bedrock()
                
                # Test with a simple request
                test_messages = [{"role": "user", "content": "Hello"}]
                self._generate_bedrock_response(test_messages)
                return True
                
            elif config["provider"] == "openai":
                if not self.openai_client:
                    api_key = st.session_state.get('openai_api_key')
                    if not api_key:
                        return False
                    self.initialize_openai(api_key)
                
                # Test with a simple request
                test_messages = [{"role": "user", "content": "Hello"}]
                self._generate_openai_response(test_messages)
                return True
                
        except Exception:
            return False
        
        return False
    
    def get_usage_stats(self) -> Dict[str, Any]:
        """Get usage statistics for the current session"""
        
        # This would track usage across the session
        # For now, return placeholder data
        return {
            'total_requests': st.session_state.get('total_model_requests', 0),
            'total_tokens': st.session_state.get('total_tokens_used', 0),
            'current_model': self.current_model,
            'session_start': st.session_state.get('session_start', datetime.now().isoformat())
        }
    
    def update_usage_stats(self, tokens_used: int):
        """Update usage statistics"""
        
        if 'total_model_requests' not in st.session_state:
            st.session_state.total_model_requests = 0
        
        if 'total_tokens_used' not in st.session_state:
            st.session_state.total_tokens_used = 0
        
        st.session_state.total_model_requests += 1
        st.session_state.total_tokens_used += tokens_used
