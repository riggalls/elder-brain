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
    
    def unload_model(self, model_name: str) -> bool:
        """
        Unload a specific model from Ollama's memory.
        
        Sends a generate request with keep_alive=0 to immediately unload the model.
        
        Args:
            model_name: Name of the model to unload
            
        Returns:
            True if successful, False otherwise
        """
        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": model_name,
                    "prompt": "",
                    "keep_alive": 0  # Immediately unload after this request
                },
                timeout=10
            )
            return response.status_code == 200
        except requests.exceptions.RequestException:
            return False
    
    def unload_all_models(self) -> int:
        """
        Attempt to unload all loaded models from Ollama's memory.
        
        Returns:
            Number of models successfully unloaded
        """
        try:
            # Get list of all models
            models = self.list_models()
            unloaded_count = 0
            
            for model in models:
                if self.unload_model(model):
                    unloaded_count += 1
            
            return unloaded_count
        except Exception:
            return 0
    
    def check_model_can_load(self, model_name: str, num_ctx: int = 2048) -> Dict[str, Any]:
        """
        Check if Ollama can load a model with the specified context size.
        
        This method attempts a minimal generation request to test if the model
        can be loaded into memory. If Ollama returns a 500 error about insufficient
        memory, we catch it and return the details.
        
        Args:
            model_name: Name of the model to check
            num_ctx: Context window size to test (default: 2048)
            
        Returns:
            Dictionary with:
                - 'can_load': bool - Whether the model can be loaded
                - 'error': str or None - Error message if it cannot load
                - 'required_gb': float or None - Required memory in GB (if available)
                - 'available_gb': float or None - Available memory in GB (if available)
        """
        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": model_name,
                    "prompt": "test",
                    "stream": False,
                    "options": {
                        "num_ctx": num_ctx,
                        "num_predict": 1  # Only generate 1 token to minimize time
                    },
                    "keep_alive": 0  # Unload immediately after
                },
                timeout=30
            )
            
            # If we get a 200, the model can load
            if response.status_code == 200:
                return {
                    'can_load': True,
                    'error': None,
                    'required_gb': None,
                    'available_gb': None
                }
            
            # If we get a 500, check if it's a memory error
            elif response.status_code == 500:
                error_text = response.text
                
                # Try to parse memory requirements from error message
                # Example: "model requires more system memory (29.0 GiB) than is available (25.4 GiB)"
                required_gb = None
                available_gb = None
                
                if "system memory" in error_text:
                    import re
                    # Extract required memory
                    required_match = re.search(r'requires.*?\((\d+\.?\d*)\s*GiB?\)', error_text)
                    if required_match:
                        required_gb = float(required_match.group(1))
                    
                    # Extract available memory
                    available_match = re.search(r'available\s*\((\d+\.?\d*)\s*GiB?\)', error_text)
                    if available_match:
                        available_gb = float(available_match.group(1))
                
                return {
                    'can_load': False,
                    'error': error_text,
                    'required_gb': required_gb,
                    'available_gb': available_gb
                }
            
            else:
                # Other error
                return {
                    'can_load': False,
                    'error': f"Unexpected status code: {response.status_code}",
                    'required_gb': None,
                    'available_gb': None
                }
                
        except requests.exceptions.Timeout:
            # Timeout might mean it's loading (which is good), or server is slow
            # We'll assume it can load but is slow
            return {
                'can_load': True,
                'error': None,
                'required_gb': None,
                'available_gb': None
            }
        except requests.exceptions.RequestException as e:
            return {
                'can_load': False,
                'error': f"Connection error: {str(e)}",
                'required_gb': None,
                'available_gb': None
            }



