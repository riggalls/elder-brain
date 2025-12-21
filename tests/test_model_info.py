import unittest
from src.utils.model_info import (
    estimate_model_memory_gb,
    format_model_display_name,
    estimate_total_memory_needed,
    get_memory_recommendation
)

class TestModelInfo(unittest.TestCase):
    
    def test_estimate_model_memory_gb(self):
        # Test known patterns
        self.assertEqual(estimate_model_memory_gb("llama3:8b"), 4.3)
        self.assertEqual(estimate_model_memory_gb("llama3:70b"), 40.0)
        self.assertEqual(estimate_model_memory_gb("mistral"), 4.3)
        self.assertEqual(estimate_model_memory_gb("tinyllama"), 0.6)
        self.assertEqual(estimate_model_memory_gb("unknown_model"), 4.0)
        
    def test_format_model_display_name(self):
        self.assertEqual(format_model_display_name("llama3", 4.3), "llama3 (~4.3 GB)")
        
    def test_estimate_total_memory_needed(self):
        # 2 models of ~4.3GB each
        models = ["llama3", "mistral"]
        total = estimate_total_memory_needed(models)
        self.assertTrue(total > 11.0 and total < 13.0)
        
        # Empty list
        self.assertEqual(estimate_total_memory_needed([]), 0.0)
        
    def test_get_memory_recommendation(self):
        available_models = ["tinyllama", "llama3", "mistral", "phi3:mini"]
        # Sizes: 0.6, 4.3, 4.3, 2.0
        
        recs = get_memory_recommendation(available_models)
        
        # Should recommend large + small for 2 instances
        combo = recs['two_instance_combo']
        self.assertTrue("llama3" in combo or "mistral" in combo)
        self.assertTrue("tinyllama" in combo)
    
    def test_get_model_size_from_ollama_success(self):
        """Test getting model size from Ollama API successfully"""
        from unittest.mock import patch, MagicMock
        
        with patch('src.utils.model_info.requests.post') as mock_post:
            mock_response = MagicMock()
            mock_response.status_code = 200
            mock_response.json.return_value = {
                "size": 4300000000  # ~4.3 GB in bytes
            }
            mock_post.return_value = mock_response
            
            from src.utils.model_info import get_model_size_from_ollama
            size_gb, success = get_model_size_from_ollama("llama3")
            
            self.assertTrue(success)
            self.assertAlmostEqual(size_gb, 4.0, places=1)
    
    def test_get_model_size_from_ollama_fallback(self):
        """Test fallback to estimation when API fails"""
        from unittest.mock import patch
        
        with patch('src.utils.model_info.requests.post') as mock_post:
            mock_post.side_effect = Exception("Connection failed")
            
            from src.utils.model_info import get_model_size_from_ollama
            size_gb, success = get_model_size_from_ollama("llama3")
            
            self.assertFalse(success)
            # Should fall back to estimation
            self.assertEqual(size_gb, 4.3)

if __name__ == '__main__':
    unittest.main()
