import unittest
from unittest.mock import patch, MagicMock
from src.utils.system_info import (
    get_available_memory_gb,
    get_total_memory_gb,
    get_gpu_vram_gb,
    get_memory_usage_percent,
    format_memory_info
)

class TestSystemInfo(unittest.TestCase):
    
    @patch('src.utils.system_info.psutil')
    def test_get_available_memory_gb(self, mock_psutil):
        # Setup mock
        mock_mem = MagicMock()
        mock_mem.available = 8.5 * (1024**3)  # 8.5 GB
        mock_psutil.virtual_memory.return_value = mock_mem
        
        # Execute
        result = get_available_memory_gb()
        
        # Assert
        self.assertEqual(result, 8.5)
        mock_psutil.virtual_memory.assert_called_once()

    @patch('src.utils.system_info.psutil')
    def test_get_total_memory_gb(self, mock_psutil):
        # Setup mock
        mock_mem = MagicMock()
        mock_mem.total = 16.0 * (1024**3)  # 16 GB
        mock_psutil.virtual_memory.return_value = mock_mem
        
        # Execute
        # Note: this function is cached
        from src.utils.system_info import get_total_memory_gb
        get_total_memory_gb.cache_clear()
        
        result = get_total_memory_gb()
        
        # Assert
        self.assertEqual(result, 16.0)

    @patch('src.utils.system_info.subprocess.run')
    @patch('src.utils.system_info.platform.system')
    def test_get_gpu_vram_gb_windows(self, mock_system, mock_run):
        # Setup
        mock_system.return_value = "Windows"
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = "8192"  # 8192 MB = 8 GB
        mock_run.return_value = mock_result
        
        # Clear cache
        from src.utils.system_info import get_gpu_vram_gb
        get_gpu_vram_gb.cache_clear()
        
        # Execute
        result = get_gpu_vram_gb()
        
        # Assert
        self.assertEqual(result, 8.0)
        mock_run.assert_called_once()
        args = mock_run.call_args[0][0]
        self.assertEqual(args[0], "nvidia-smi")

    @patch('src.utils.system_info.subprocess.run')
    def test_get_gpu_vram_gb_failure(self, mock_run):
        # Setup failure
        mock_run.side_effect = Exception("No GPU")
        
        # Clear cache
        from src.utils.system_info import get_gpu_vram_gb
        get_gpu_vram_gb.cache_clear()
        
        # Execute
        result = get_gpu_vram_gb()
        
        # Assert
        self.assertEqual(result, 0.0)

    @patch('src.utils.system_info.psutil')
    def test_format_memory_info(self, mock_psutil):
        # Setup
        mock_mem = MagicMock()
        mock_mem.available = 8.0 * (1024**3)
        mock_mem.total = 16.0 * (1024**3)
        mock_mem.percent = 50.0
        mock_psutil.virtual_memory.return_value = mock_mem
        
        # Clear caches
        from src.utils.system_info import get_total_memory_gb
        get_total_memory_gb.cache_clear()
        
        # Execute
        result = format_memory_info()
        
        # Assert
        self.assertIn("8.0 GB available", result)
        self.assertIn("16.0 GB total", result)
        self.assertIn("50% in use", result)

if __name__ == '__main__':
    unittest.main()
