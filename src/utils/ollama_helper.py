"""Utilities for interacting with Ollama API"""

import requests
from typing import List, Dict, Any, Optional


class OllamaHelper:
    """Helper class for Ollama API operations"""
    
    def __init__(self, base_url: str = "http://localhost:11434"):
        """
        Initialize Ollama helper.
        
        Args:
            base_url: Base URL of the Ollama server (default: http://localhost:11434)
        """
        self.base_url = base_url.rstrip('/')
    
    def list_models(self) -> List[str]:
        """
        Retrieve list of all models available on the Ollama server.
        
        Returns:
            List of model names
            
        Raises:
            RuntimeError: If unable to connect to Ollama server
        """
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=10)
            response.raise_for_status()
            
            data = response.json()
            models = data.get('models', [])
            
            # Extract model names
            model_names = [model['name'] for model in models]
            
            return sorted(model_names)
            
        except requests.exceptions.RequestException as e:
            raise RuntimeError(
                f"Failed to connect to Ollama server at {self.base_url}. "
                f"Make sure Ollama is running. Error: {e}"
            )
    
    def get_model_info(self, model_name: str) -> Optional[Dict[str, Any]]:
        """
        Get detailed information about a specific model.
        
        Args:
            model_name: Name of the model
            
        Returns:
            Dictionary with model information or None if not found
        """
        try:
            response = requests.post(
                f"{self.base_url}/api/show",
                json={"name": model_name},
                timeout=10
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException:
            return None
    
    def is_server_running(self) -> bool:
        """
        Check if Ollama server is running and accessible.
        
        Returns:
            True if server is running, False otherwise
        """
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except requests.exceptions.RequestException:
            return False



