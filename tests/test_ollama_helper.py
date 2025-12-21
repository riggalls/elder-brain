import unittest
import requests
from unittest.mock import patch, MagicMock
from src.utils.ollama_helper import OllamaHelper

class TestOllamaHelper(unittest.TestCase):
    
    def setUp(self):
        self.helper = OllamaHelper("http://test:11434")
    
    @patch('src.utils.ollama_helper.requests.get')
    def test_list_models(self, mock_get):
        # Setup success response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "models": [
                {"name": "llama3:latest"},
                {"name": "mistral:latest"}
            ]
        }
        mock_get.return_value = mock_response
        
        # Execute
        models = self.helper.list_models()
        
        # Assert
        self.assertEqual(len(models), 2)
        self.assertIn("llama3:latest", models)
        self.assertIn("mistral:latest", models)
        mock_get.assert_called_with("http://test:11434/api/tags", timeout=10)
        
    @patch('src.utils.ollama_helper.requests.get')
    def test_is_server_running(self, mock_get):
        # Success case
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_get.return_value = mock_response
        self.assertTrue(self.helper.is_server_running())
        
        # Failure case
        mock_get.side_effect = requests.exceptions.RequestException("Connection failed")
        self.assertFalse(self.helper.is_server_running())
        
    @patch('src.utils.ollama_helper.requests.post')
    def test_unload_model(self, mock_post):
        # Success
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_post.return_value = mock_response
        
        self.assertTrue(self.helper.unload_model("llama3"))
        
        args = mock_post.call_args[1]['json']
        self.assertEqual(args['model'], "llama3")
        self.assertEqual(args['keep_alive'], 0)
        
    @patch('src.utils.ollama_helper.requests.post')
    def test_check_model_can_load_success(self, mock_post):
        # Setup success
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_post.return_value = mock_response
        
        result = self.helper.check_model_can_load("llama3")
        
        self.assertTrue(result['can_load'])
        self.assertIsNone(result['error'])
        
    @patch('src.utils.ollama_helper.requests.post')
    def test_check_model_can_load_memory_error(self, mock_post):
        # Setup memory error (500)
        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_response.text = "model requires more system memory (8.0 GiB) than is available (4.0 GiB)"
        mock_post.return_value = mock_response
        
        result = self.helper.check_model_can_load("llama3")
        
        self.assertFalse(result['can_load'])
        self.assertEqual(result['required_gb'], 8.0)
        self.assertEqual(result['available_gb'], 4.0)
    
    @patch('src.utils.ollama_helper.requests.post')
    def test_get_model_info_success(self, mock_post):
        """Test getting model info successfully"""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "modelfile": "FROM llama3",
            "parameters": "temperature 0.7",
            "template": "{{ .System }}",
            "details": {
                "format": "gguf",
                "family": "llama"
            }
        }
        mock_post.return_value = mock_response
        
        result = self.helper.get_model_info("llama3")
        
        self.assertIsNotNone(result)
        self.assertIn("modelfile", result)
        self.assertIn("details", result)
        mock_post.assert_called_with(
            "http://test:11434/api/show",
            json={"name": "llama3"},
            timeout=10
        )
    
    @patch('src.utils.ollama_helper.requests.post')
    def test_get_model_info_not_found(self, mock_post):
        """Test getting info for non-existent model"""
        mock_post.side_effect = requests.exceptions.RequestException("Not found")
        
        result = self.helper.get_model_info("nonexistent")
        
        self.assertIsNone(result)
    
    @patch.object(OllamaHelper, 'list_models')
    @patch.object(OllamaHelper, 'unload_model')
    def test_unload_all_models_success(self, mock_unload, mock_list):
        """Test unloading all models successfully"""
        mock_list.return_value = ["llama3", "mistral", "phi3"]
        mock_unload.return_value = True
        
        count = self.helper.unload_all_models()
        
        self.assertEqual(count, 3)
        self.assertEqual(mock_unload.call_count, 3)
    
    @patch.object(OllamaHelper, 'list_models')
    @patch.object(OllamaHelper, 'unload_model')
    def test_unload_all_models_partial_failure(self, mock_unload, mock_list):
        """Test unloading when some models fail"""
        mock_list.return_value = ["llama3", "mistral", "phi3"]
        # First succeeds, second fails, third succeeds
        mock_unload.side_effect = [True, False, True]
        
        count = self.helper.unload_all_models()
        
        self.assertEqual(count, 2)
    
    @patch.object(OllamaHelper, 'list_models')
    def test_unload_all_models_exception(self, mock_list):
        """Test unload all when list_models fails"""
        mock_list.side_effect = Exception("Connection failed")
        
        count = self.helper.unload_all_models()
        
        self.assertEqual(count, 0)
    
    @patch('src.utils.ollama_helper.requests.post')
    def test_check_model_can_load_timeout(self, mock_post):
        """Test check_model_can_load with timeout"""
        mock_post.side_effect = requests.exceptions.Timeout("Timeout")
        
        result = self.helper.check_model_can_load("llama3")
        
        # Timeout is treated as "can load" (model might just be slow)
        self.assertTrue(result['can_load'])
        self.assertIsNone(result['error'])

if __name__ == '__main__':
    unittest.main()
