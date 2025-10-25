"""System information utilities"""

import psutil


def get_available_memory_gb() -> float:
    """
    Get available system memory in GB.
    
    Returns:
        Available memory in GB
    """
    try:
        # Get virtual memory info
        mem = psutil.virtual_memory()
        # Available memory in GB
        available_gb = mem.available / (1024**3)
        return available_gb
    except Exception:
        # Fallback if psutil fails
        return 12.0  # Conservative estimate


def get_total_memory_gb() -> float:
    """
    Get total system memory in GB.
    
    Returns:
        Total memory in GB
    """
    try:
        mem = psutil.virtual_memory()
        total_gb = mem.total / (1024**3)
        return total_gb
    except Exception:
        return 16.0  # Conservative estimate


def get_memory_usage_percent() -> float:
    """
    Get current memory usage percentage.
    
    Returns:
        Memory usage as percentage (0-100)
    """
    try:
        mem = psutil.virtual_memory()
        return mem.percent
    except Exception:
        return 0.0


def format_memory_info() -> str:
    """
    Format memory information for display.
    
    Returns:
        Formatted string with memory info
    """
    try:
        available = get_available_memory_gb()
        total = get_total_memory_gb()
        percent_used = get_memory_usage_percent()
        
        return (
            f"💾 System Memory: {available:.1f} GB available of {total:.1f} GB total "
            f"({percent_used:.0f}% in use)"
        )
    except Exception:
        return "💾 Memory info unavailable"



