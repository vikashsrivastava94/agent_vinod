"""
Comprehensive Amazon Bedrock Model Configuration
Updated: August 2025
Contains all available Claude 4, Claude 3.x, and other models with proper Bedrock naming conventions
"""

# Complete Amazon Bedrock Model Registry (Updated August 2025)
BEDROCK_MODELS_COMPLETE = {
    # ========== ANTHROPIC CLAUDE 4 MODELS (LATEST 2025) ==========
    "claude-opus-4-1": "anthropic.claude-opus-4-1-20250805-v1:0",
    "claude-opus-4": "anthropic.claude-opus-4-20250514-v1:0",
    "claude-sonnet-4": "anthropic.claude-sonnet-4-20250514-v1:0",
    
    # ========== ANTHROPIC CLAUDE 3.7 MODELS ==========
    "claude-3-7-sonnet": "anthropic.claude-3-7-sonnet-20250219-v1:0",
    
    # ========== ANTHROPIC CLAUDE 3.5 MODELS ==========
    "claude-3-5-sonnet-v2": "anthropic.claude-3-5-sonnet-20241022-v2:0",
    "claude-3-5-sonnet": "anthropic.claude-3-5-sonnet-20240620-v1:0",
    "claude-3-5-haiku": "anthropic.claude-3-5-haiku-20241022-v1:0",
    
    # ========== ANTHROPIC CLAUDE 3 MODELS ==========
    "claude-3-opus": "anthropic.claude-3-opus-20240229-v1:0",
    "claude-3-sonnet": "anthropic.claude-3-sonnet-20240229-v1:0",
    "claude-3-haiku": "anthropic.claude-3-haiku-20240307-v1:0",
    
    # ========== AMAZON NOVA MODELS ==========
    "nova-premier": "amazon.nova-premier-v1:0",
    "nova-pro": "amazon.nova-pro-v1:0",
    "nova-lite": "amazon.nova-lite-v1:0",
    "nova-micro": "amazon.nova-micro-v1:0",
    
    # ========== AMAZON TITAN MODELS ==========
    "titan-text-premier": "amazon.titan-text-premier-v1:0",
    "titan-text-express": "amazon.titan-text-express-v1",
    "titan-text-lite": "amazon.titan-text-lite-v1",
    
    # ========== META LLAMA 4 MODELS ==========
    "llama-4-scout-17b": "meta.llama4-scout-17b-instruct-v1:0",
    "llama-4-maverick-17b": "meta.llama4-maverick-17b-instruct-v1:0",
    
    # ========== META LLAMA 3.x MODELS ==========
    "llama-3-3-70b": "meta.llama3-3-70b-instruct-v1:0",
    "llama-3-2-90b": "meta.llama3-2-90b-instruct-v1:0",
    "llama-3-2-11b": "meta.llama3-2-11b-instruct-v1:0",
    "llama-3-2-3b": "meta.llama3-2-3b-instruct-v1:0",
    "llama-3-2-1b": "meta.llama3-2-1b-instruct-v1:0",
    "llama-3-1-70b": "meta.llama3-1-70b-instruct-v1:0",
    "llama-3-1-8b": "meta.llama3-1-8b-instruct-v1:0",
    
    # ========== DEEPSEEK MODELS ==========
    "deepseek-r1": "deepseek.r1-v1:0",
    
    # ========== MISTRAL MODELS ==========
    "pixtral-large": "mistral.pixtral-large-2502-v1:0",
    "mistral-large": "mistral.mistral-large-2402-v1:0",
    "mistral-small": "mistral.mistral-small-2402-v1:0",
    "mistral-7b": "mistral.mistral-7b-instruct-v0:2",
    "mixtral-8x7b": "mistral.mixtral-8x7b-instruct-v0:1",
    
    # ========== COHERE MODELS ==========
    "command-r-plus": "cohere.command-r-plus-v1:0",
    "command-r": "cohere.command-r-v1:0",
    
    # ========== AI21 MODELS ==========
    "jamba-1-5-large": "ai21.jamba-1-5-large-v1:0",
    "jamba-1-5-mini": "ai21.jamba-1-5-mini-v1:0",
    "jamba-instruct": "ai21.jamba-instruct-v1:0",
}

# UI-Friendly Model Categories
MODEL_CATEGORIES_UI = {
    "🚀 Claude 4 (Latest 2025)": [
        "claude-opus-4-1", "claude-opus-4", "claude-sonnet-4"
    ],
    "⭐ Claude 3.7 (New)": [
        "claude-3-7-sonnet"
    ],
    "✅ Claude 3.5 (Recommended)": [
        "claude-3-5-sonnet-v2", "claude-3-5-sonnet", "claude-3-5-haiku"
    ],
    "🔥 Claude 3 (Stable)": [
        "claude-3-opus", "claude-3-sonnet", "claude-3-haiku"
    ],
    "🌟 Amazon Nova (Multimodal)": [
        "nova-premier", "nova-pro", "nova-lite", "nova-micro"
    ],
    "📝 Amazon Titan (Text)": [
        "titan-text-premier", "titan-text-express", "titan-text-lite"
    ],
    "🦙 Meta Llama 4": [
        "llama-4-scout-17b", "llama-4-maverick-17b"
    ],
    "🦙 Meta Llama 3.x": [
        "llama-3-3-70b", "llama-3-2-90b", "llama-3-2-11b", "llama-3-2-3b", "llama-3-2-1b"
    ],
    "🧠 DeepSeek": [
        "deepseek-r1"
    ],
    "🌊 Mistral": [
        "pixtral-large", "mistral-large", "mistral-small"
    ],
    "💬 Cohere": [
        "command-r-plus", "command-r"
    ],
    "🔬 AI21": [
        "jamba-1-5-large", "jamba-1-5-mini"
    ]
}

# Model Information and Capabilities
MODEL_INFO = {
    "claude-opus-4-1": {
        "name": "Claude Opus 4.1",
        "provider": "Anthropic",
        "capabilities": ["text", "image", "reasoning", "coding"],
        "context_length": "200k",
        "release_date": "2025-08",
        "recommended": True
    },
    "claude-opus-4": {
        "name": "Claude Opus 4",
        "provider": "Anthropic", 
        "capabilities": ["text", "image", "reasoning", "coding"],
        "context_length": "200k",
        "release_date": "2025-05",
        "recommended": True
    },
    "claude-sonnet-4": {
        "name": "Claude Sonnet 4",
        "provider": "Anthropic",
        "capabilities": ["text", "image", "reasoning", "coding"],
        "context_length": "200k", 
        "release_date": "2025-05",
        "recommended": True
    },
    "claude-3-7-sonnet": {
        "name": "Claude 3.7 Sonnet",
        "provider": "Anthropic",
        "capabilities": ["text", "image", "reasoning"],
        "context_length": "200k",
        "release_date": "2025-02",
        "recommended": True
    }
}

# Inference Profile Mappings (for cross-region access)
INFERENCE_PROFILES = {
    "us": {
        # Claude 4 Models (require inference profiles)
        "claude-opus-4-1": "us.anthropic.claude-opus-4-1-20250805-v1:0",
        "claude-opus-4": "us.anthropic.claude-opus-4-20250514-v1:0",
        "claude-sonnet-4": "us.anthropic.claude-sonnet-4-20250514-v1:0",
        "claude-3-7-sonnet": "us.anthropic.claude-3-7-sonnet-20250219-v1:0",
        # Claude 3.5 Models
        "claude-3-5-sonnet-v2": "us.anthropic.claude-3-5-sonnet-20241022-v2:0",
        "claude-3-5-haiku": "us.anthropic.claude-3-5-haiku-20241022-v1:0",
        # Claude 3 Models
        "claude-3-opus": "us.anthropic.claude-3-opus-20240229-v1:0",
        "claude-3-sonnet": "us.anthropic.claude-3-sonnet-20240229-v1:0",
        "claude-3-haiku": "us.anthropic.claude-3-haiku-20240307-v1:0",
        # Nova Models
        "nova-premier": "us.amazon.nova-premier-v1:0",
        "nova-pro": "us.amazon.nova-pro-v1:0",
        "nova-lite": "us.amazon.nova-lite-v1:0",
        "nova-micro": "us.amazon.nova-micro-v1:0",
        # Llama Models
        "llama-4-scout-17b": "us.meta.llama4-scout-17b-instruct-v1:0",
        "llama-4-maverick-17b": "us.meta.llama4-maverick-17b-instruct-v1:0",
        "llama-3-3-70b": "us.meta.llama3-3-70b-instruct-v1:0",
        "llama-3-1-70b": "us.meta.llama3-1-70b-instruct-v1:0",
        "llama-3-1-8b": "us.meta.llama3-1-8b-instruct-v1:0",
        # Other Models
        "deepseek-r1": "us.deepseek.r1-v1:0",
        "pixtral-large": "us.mistral.pixtral-large-2502-v1:0",
    },
    "eu": {
        "claude-3-5-sonnet-v2": "eu.anthropic.claude-3-5-sonnet-20241022-v2:0", 
        "claude-3-5-haiku": "eu.anthropic.claude-3-5-haiku-20241022-v1:0",
    }
}

def get_model_id(model_key: str, region: str = "us") -> str:
    """Get the full Bedrock model ID for a given model key"""
    
    # For Claude 4 models and other models that require inference profiles, 
    # prioritize inference profiles
    if region in INFERENCE_PROFILES and model_key in INFERENCE_PROFILES[region]:
        return INFERENCE_PROFILES[region][model_key]
    
    # Fall back to direct model access for older models
    if model_key in BEDROCK_MODELS_COMPLETE:
        return BEDROCK_MODELS_COMPLETE[model_key]
    
    raise ValueError(f"Model {model_key} not found in configuration")

def list_claude_4_models():
    """List all Claude 4 models"""
    return [model for model in BEDROCK_MODELS_COMPLETE.keys() if "claude" in model and "4" in model]

def list_all_models():
    """List all available models"""
    return list(BEDROCK_MODELS_COMPLETE.keys())

def get_model_info(model_key: str):
    """Get information about a specific model"""
    return MODEL_INFO.get(model_key, {"name": model_key, "provider": "Unknown"})

if __name__ == "__main__":
    print("Claude 4 Models Available:")
    for model in list_claude_4_models():
        print(f"  - {model}: {get_model_id(model)}")
    
    print(f"\nTotal Models Available: {len(list_all_models())}")
