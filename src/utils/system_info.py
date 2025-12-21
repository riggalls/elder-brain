"""System information utilities"""

import psutil
import subprocess
import platform
from functools import lru_cache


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


@lru_cache(maxsize=1)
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


@lru_cache(maxsize=1)
def get_gpu_vram_gb() -> float:
    """
    Get total GPU VRAM in GB.
    
    Attempts to detect NVIDIA GPU VRAM using nvidia-smi.
    Falls back to 0.0 if no GPU is detected or command fails.
    
    Returns:
        Total GPU VRAM in GB, or 0.0 if not available
    """
    try:
        # Try nvidia-smi for NVIDIA GPUs
        if platform.system() == "Windows":
            result = subprocess.run(
                ["nvidia-smi", "--query-gpu=memory.total", "--format=csv,noheader,nounits"],
                capture_output=True,
                text=True,
                timeout=5
            )
        else:
            result = subprocess.run(
                ["nvidia-smi", "--query-gpu=memory.total", "--format=csv,noheader,nounits"],
                capture_output=True,
                text=True,
                timeout=5,
                shell=False
            )
        
        if result.returncode == 0:
            # Parse output (in MB)
            vram_mb = float(result.stdout.strip().split('\n')[0])
            vram_gb = vram_mb / 1024.0
            return vram_gb
        else:
            return 0.0
            
    except Exception:
        # No GPU or nvidia-smi not available
        return 0.0


def get_available_gpu_vram_gb() -> float:
    """
    Get available (free) GPU VRAM in GB.
    
    Returns:
        Available GPU VRAM in GB, or 0.0 if not available
    """
    try:
        if platform.system() == "Windows":
            result = subprocess.run(
                ["nvidia-smi", "--query-gpu=memory.free", "--format=csv,noheader,nounits"],
                capture_output=True,
                text=True,
                timeout=5
            )
        else:
            result = subprocess.run(
                ["nvidia-smi", "--query-gpu=memory.free", "--format=csv,noheader,nounits"],
                capture_output=True,
                text=True,
                timeout=5,
                shell=False
            )
        
        if result.returncode == 0:
            # Parse output (in MB)
            vram_mb = float(result.stdout.strip().split('\n')[0])
            vram_gb = vram_mb / 1024.0
            return vram_gb
        else:
            return 0.0
            
    except Exception:
        return 0.0



