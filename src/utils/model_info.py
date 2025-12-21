"""Model information and memory estimation utilities"""

from typing import Dict, Tuple
import requests


def estimate_model_memory_gb(model_name: str) -> float:
    """
    Estimate memory requirements for a model based on common patterns.
    
    Args:
        model_name: Name of the model (e.g., "llama3:latest")
        
    Returns:
        Estimated memory in GB
    """
    model_lower = model_name.lower()
    
    # Size estimation patterns
    # IMPORTANT: Check specific sizes FIRST before generic model names
    # Otherwise "llama3:70b" would match "llama3" and return 4.3 GB instead of 40 GB!
    
    if 'tinyllama' in model_lower or 'tiny' in model_lower:
        return 0.6
    elif '1b' in model_lower or '1.5b' in model_lower:
        return 1.0
    elif '2b' in model_lower or 'phi3:mini' in model_lower:
        return 2.0
    elif '3b' in model_lower:
        return 2.5
    elif '4b' in model_lower or 'gemma3:4b' in model_lower:
        return 3.1
    elif '70b' in model_lower:
        return 40.0
    elif '34b' in model_lower:
        return 20.0
    elif '13b' in model_lower:
        return 8.0
    elif '7b' in model_lower or 'mistral' in model_lower or 'llama3' in model_lower:
        return 4.3
    else:
        # Default estimate for unknown models
        return 4.0


def get_model_size_from_ollama(model_name: str, base_url: str = "http://localhost:11434") -> Tuple[float, bool]:
    """
    Get actual model size from Ollama API.
    
    Args:
        model_name: Name of the model
        base_url: Ollama server URL
        
    Returns:
        Tuple of (size in GB, success flag)
    """
    try:
        response = requests.post(
            f"{base_url}/api/show",
            json={"name": model_name},
            timeout=5
        )
        
        if response.status_code == 200:
            data = response.json()
            size_bytes = data.get('size', 0)
            size_gb = size_bytes / (1024**3)
            return (size_gb, True)
    except Exception:
        pass
    
    # Fallback to estimation
    return (estimate_model_memory_gb(model_name), False)


def format_model_display_name(model_name: str, size_gb: float) -> str:
    """
    Format model name with size for display in UI.
    
    Args:
        model_name: Original model name
        size_gb: Size in GB
        
    Returns:
        Formatted string like "llama3:latest (~4.3 GB)"
    """
    return f"{model_name} (~{size_gb:.1f} GB)"


def estimate_total_memory_needed(model_names: list) -> float:
    """
    Estimate total memory needed for multiple models.
    Includes overhead for running models (context, activations, etc.)
    
    Args:
        model_names: List of model names
        
    Returns:
        Total estimated memory in GB including overhead
    """
    if not model_names:
        return 0.0
    
    base_memory = sum(estimate_model_memory_gb(name) for name in model_names if name)
    
    # Add overhead per model:
    # With num_ctx=4096, context overhead is reduced
    # - Base overhead: ~1.0 GB per model for Ollama runtime and limited context buffers
    # - Additional overhead: 15% of model size for activations and workspace
    num_models = len([m for m in model_names if m])
    overhead = (num_models * 1.0) + (base_memory * 0.15)
    
    total = base_memory + overhead
    return total


def get_memory_recommendation(available_models: list, target_instances: int = 4) -> Dict:
    """
    Get memory-aware model recommendations.
    
    Args:
        available_models: List of available model names
        target_instances: Number of instances to run (default 4)
        
    Returns:
        Dictionary with recommendations
    """
    # Estimate sizes
    model_sizes = {
        model: estimate_model_memory_gb(model)
        for model in available_models
    }
    
    # Sort by size
    sorted_models = sorted(model_sizes.items(), key=lambda x: x[1])
    
    # Conservative estimate: assume 14GB available (common lower bound)
    available_memory = 14.0
    
    recommendations = {
        'two_instance_combo': [],
        'three_instance_combo': [],
        'four_instance_combo': [],
        'warning': None
    }
    
    # Two instance recommendation: 1 large + 1 small
    if len(sorted_models) >= 2:
        large_models = [m for m, s in sorted_models if s >= 3.0]
        small_models = [m for m, s in sorted_models if s <= 2.0]
        
        if large_models and small_models:
            recommendations['two_instance_combo'] = [large_models[0], small_models[0]]
    
    # Three instance recommendation: all small/medium
    small_medium = [m for m, s in sorted_models if s <= 3.5]
    if len(small_medium) >= 3:
        total = sum(model_sizes[m] for m in small_medium[:3])
        if total < available_memory:
            recommendations['three_instance_combo'] = small_medium[:3]
    
    # Four instance recommendation: all small
    small_only = [m for m, s in sorted_models if s <= 2.0]
    if len(small_only) >= 4:
        total = sum(model_sizes[m] for m in small_only[:4])
        if total < available_memory:
            recommendations['four_instance_combo'] = small_only[:4]
    
    return recommendations



