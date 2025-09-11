"""Model availability checker for Ollama models."""

import requests
import sys
import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class ModelAvailabilityError(Exception):
    """Raised when a model is not available or Ollama is not accessible."""
    pass

def check_ollama_running(host: str = "localhost", port: int = 11434) -> bool:
    """Check if Ollama service is running and accessible."""
    try:
        response = requests.get(f"http://{host}:{port}/api/tags", timeout=5)
        return response.status_code == 200
    except requests.exceptions.RequestException:
        return False

def get_available_models(host: str = "localhost", port: int = 11434) -> List[Dict[str, Any]]:
    """Get list of available models from Ollama."""
    try:
        response = requests.get(f"http://{host}:{port}/api/tags", timeout=10)
        response.raise_for_status()
        data = response.json()
        return data.get("models", [])
    except requests.exceptions.RequestException as e:
        raise ModelAvailabilityError(f"Failed to get models from Ollama: {e}")

def check_model_availability(model_name: str, host: str = "localhost", port: int = 11434) -> bool:
    """Check if a specific model is available in Ollama."""
    try:
        models = get_available_models(host, port)
        available_model_names = [model["name"] for model in models]
        
        # Check exact match first
        if model_name in available_model_names:
            return True
        
        # Check for partial matches (e.g., "starcoder2" matches "starcoder2:latest")
        for available_name in available_model_names:
            if model_name in available_name or available_name.startswith(model_name):
                return True
        
        return False
    except ModelAvailabilityError:
        raise
    except Exception as e:
        raise ModelAvailabilityError(f"Error checking model availability: {e}")

def verify_model_and_exit_on_error(model_name: str, host: str = "localhost", port: int = 11434) -> None:
    """
    Verify model availability and exit with error message if not found.
    
    This function performs comprehensive checks:
    1. Ollama service accessibility
    2. Model availability
    3. Provides helpful error messages and suggestions
    """
    print(f"🔍 Checking model availability: {model_name}")
    
    # Check if Ollama is running
    if not check_ollama_running(host, port):
        print(f"❌ ERROR: Ollama service is not accessible at {host}:{port}")
        print("   Please ensure Ollama is running:")
        print("   • Start Ollama: ollama serve")
        print("   • Or check if Ollama is installed: https://ollama.ai/")
        sys.exit(1)
    
    print(f"✅ Ollama service is running at {host}:{port}")
    
    # Get available models
    try:
        available_models = get_available_models(host, port)
        available_model_names = [model["name"] for model in available_models]
        
        if not available_models:
            print("❌ ERROR: No models found in Ollama")
            print("   Please pull a model first:")
            print(f"   • ollama pull {model_name}")
            print("   • ollama pull starcoder2")
            print("   • ollama pull deepseek-coder")
            sys.exit(1)
        
        print(f"📋 Found {len(available_models)} available models")
        
    except ModelAvailabilityError as e:
        print(f"❌ ERROR: {e}")
        print("   Please check your Ollama installation and try again.")
        sys.exit(1)
    
    # Check specific model availability
    try:
        if check_model_availability(model_name, host, port):
            print(f"✅ Model '{model_name}' is available")
            return
        else:
            print(f"❌ ERROR: Model '{model_name}' is not available")
            print(f"   Available models:")
            for model_name_available in sorted(available_model_names):
                print(f"   • {model_name_available}")
            print(f"\n   To pull the required model:")
            print(f"   • ollama pull {model_name}")
            print(f"   • Or use one of the available models above")
            sys.exit(1)
    
    except ModelAvailabilityError as e:
        print(f"❌ ERROR: {e}")
        sys.exit(1)

def list_available_models(host: str = "localhost", port: int = 11434) -> None:
    """List all available models for debugging."""
    try:
        if not check_ollama_running(host, port):
            print(f"❌ Ollama service is not accessible at {host}:{port}")
            return
        
        models = get_available_models(host, port)
        if not models:
            print("No models available")
            return
        
        print(f"Available models ({len(models)}):")
        for model in models:
            name = model.get("name", "Unknown")
            size = model.get("size", 0)
            size_gb = size / (1024**3) if size > 0 else 0
            modified = model.get("modified_at", "Unknown")
            print(f"  • {name} ({size_gb:.1f}GB) - {modified}")
    
    except Exception as e:
        print(f"Error listing models: {e}")

if __name__ == "__main__":
    # For testing
    if len(sys.argv) > 1:
        model_name = sys.argv[1]
        verify_model_and_exit_on_error(model_name)
    else:
        list_available_models()