#!/usr/bin/env python3
"""
Simple Bedrock integration without Streamlit dependencies
"""

import boto3
import json
from typing import Optional

def invoke_bedrock_model(
    model_name: str,
    prompt: str,
    temperature: float = 0.7,
    max_tokens: int = 2000
) -> Optional[str]:
    """
    Simple Bedrock model invocation
    """
    try:
        # Initialize Bedrock client
        bedrock = boto3.client('bedrock-runtime', region_name='us-east-1')
        
        # Map model names to Bedrock model IDs
        model_mapping = {
            "anthropic.claude-3-haiku-20240307-v1:0": "anthropic.claude-3-haiku-20240307-v1:0",
            "anthropic.claude-3-sonnet-20240229-v1:0": "anthropic.claude-3-sonnet-20240229-v1:0",
            "anthropic.claude-3-opus-20240229-v1:0": "anthropic.claude-3-opus-20240229-v1:0",
            "anthropic.claude-3-5-sonnet-20240620-v1:0": "anthropic.claude-3-5-sonnet-20240620-v1:0",
            "us.anthropic.claude-3-5-haiku-20241022-v1:0": "us.anthropic.claude-3-5-haiku-20241022-v1:0",
            "amazon.titan-text-express-v1": "amazon.titan-text-express-v1",
            "amazon.titan-text-lite-v1": "amazon.titan-text-lite-v1"
        }
        
        model_id = model_mapping.get(model_name, model_name)
        
        # Prepare request based on model type
        if "claude" in model_id.lower():
            # Claude models
            body = {
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": max_tokens,
                "temperature": temperature,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            }
        elif "titan" in model_id.lower():
            # Titan models
            body = {
                "inputText": prompt,
                "textGenerationConfig": {
                    "maxTokenCount": max_tokens,
                    "temperature": temperature,
                    "topP": 0.9,
                    "stopSequences": []
                }
            }
        else:
            return f"Unsupported model: {model_id}"
        
        # Invoke model
        response = bedrock.invoke_model(
            modelId=model_id,
            body=json.dumps(body),
            contentType='application/json'
        )
        
        # Parse response
        response_body = json.loads(response['body'].read())
        
        if "claude" in model_id.lower():
            return response_body['content'][0]['text']
        elif "titan" in model_id.lower():
            return response_body['results'][0]['outputText']
        else:
            return str(response_body)
            
    except Exception as e:
        print(f"Bedrock invocation error: {e}")
        return None
