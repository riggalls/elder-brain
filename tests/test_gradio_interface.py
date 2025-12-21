"""Unit tests for Gradio UI layer"""

import unittest
import tempfile
import json
from pathlib import Path
from unittest.mock import patch, MagicMock, call
from datetime import datetime

# Mock gradio before importing the module
import sys
sys.modules['gradio'] = MagicMock()

from src.ui.gradio_interface import TournamentUI
from src.core.tournament_manager import InstanceResponse


class TestTournamentUI(unittest.TestCase):
    """Test TournamentUI class logic (without Gradio rendering)"""
    
    def setUp(self):
        """Set up test fixtures"""
        # Create a temporary directory for config files
        self.temp_dir = tempfile.mkdtemp()
        self.config_file = Path(self.temp_dir) / "model_config.json"
        
        # Mock the tournament manager
        with patch('src.ui.gradio_interface.TournamentManager'):
            with patch('src.ui.gradio_interface.OllamaHelper') as mock_ollama:
                # Mock list_models to return empty list
                mock_ollama.return_value.list_models.return_value = []
                
                self.ui = TournamentUI()
                self.ui.config_file = self.config_file
    
    def tearDown(self):
        """Clean up test fixtures"""
        if self.config_file.exists():
            self.config_file.unlink()
    
    # ========== Configuration Persistence Tests ==========
    
    def test_load_model_config_file_not_exists(self):
        """Test loading config when file doesn't exist"""
        result = self.ui._load_model_config()
        self.assertEqual(result, {})
    
    def test_save_and_load_model_config(self):
        """Test saving and loading model configuration"""
        config = {
            "instance_1": "llama3",
            "instance_2": "mistral",
            "summarization_model": "llama3"
        }
        
        self.ui._save_model_config(config)
        self.assertTrue(self.config_file.exists())
        
        loaded_config = self.ui._load_model_config()
        self.assertEqual(loaded_config, config)
    
    def test_save_model_config_filters_none_values(self):
        """Test that None values are filtered when saving"""
        config = {
            "instance_1": "llama3",
            "instance_2": None,
            "instance_3": "mistral"
        }
        
        self.ui._save_model_config(config)
        
        loaded_config = self.ui._load_model_config()
        self.assertNotIn("instance_2", loaded_config)
        self.assertIn("instance_1", loaded_config)
        self.assertIn("instance_3", loaded_config)
    
    def test_load_model_config_invalid_json(self):
        """Test loading config with invalid JSON"""
        # Write invalid JSON
        with open(self.config_file, 'w') as f:
            f.write("{invalid json")
        
        result = self.ui._load_model_config()
        self.assertEqual(result, {})
    
    # ========== Persona Loading Tests ==========
    
    @patch('src.ui.gradio_interface.Path')
    def test_load_personas_directory_not_exists(self, mock_path):
        """Test loading personas when directory doesn't exist"""
        mock_path.return_value.parent.parent.parent.__truediv__.return_value.exists.return_value = False
        
        self.ui._load_personas()
        self.assertEqual(self.ui.available_personas, {})
    
    @patch('src.ui.gradio_interface.Path')
    def test_load_personas_success(self, mock_path):
        """Test successful persona loading"""
        # Mock persona directory with files
        mock_personas_dir = MagicMock()
        mock_personas_dir.exists.return_value = True
        
        mock_file1 = MagicMock()
        mock_file1.stem = "Senior Dev"
        mock_file1.read_text.return_value = "You are a senior developer."
        
        mock_file2 = MagicMock()
        mock_file2.stem = "Product Owner"
        mock_file2.read_text.return_value = "You are a product owner."
        
        mock_personas_dir.glob.return_value = [mock_file1, mock_file2]
        mock_path.return_value.parent.parent.parent.__truediv__.return_value = mock_personas_dir
        
        self.ui._load_personas()
        
        self.assertEqual(len(self.ui.available_personas), 2)
        self.assertIn("Senior Dev", self.ui.available_personas)
        self.assertIn("Product Owner", self.ui.available_personas)
    
    @patch('src.ui.gradio_interface.Path')
    def test_load_personas_skips_empty_files(self, mock_path):
        """Test that empty persona files are skipped"""
        mock_personas_dir = MagicMock()
        mock_personas_dir.exists.return_value = True
        
        mock_file1 = MagicMock()
        mock_file1.stem = "Empty Persona"
        mock_file1.read_text.return_value = ""  # Empty content
        
        mock_personas_dir.glob.return_value = [mock_file1]
        mock_path.return_value.parent.parent.parent.__truediv__.return_value = mock_personas_dir
        
        self.ui._load_personas()
        
        self.assertEqual(len(self.ui.available_personas), 0)
    
    # ========== Memory and Parallel Decision Tests ==========
    
    @patch('src.ui.gradio_interface.get_available_memory_gb')
    @patch('src.ui.gradio_interface.get_gpu_vram_gb')
    @patch('src.ui.gradio_interface.estimate_model_memory_gb')
    def test_should_run_parallel_sufficient_resources(
        self, 
        mock_estimate, 
        mock_gpu, 
        mock_ram
    ):
        """Test parallel decision when resources are sufficient"""
        # Setup: 24GB RAM, 16GB VRAM, 4GB model
        mock_ram.return_value = 24.0
        mock_gpu.return_value = 16.0
        mock_estimate.return_value = 4.0
        
        configured_models = ["llama3"]
        result = self.ui._should_run_parallel(configured_models)
        
        # Should run parallel: 
        # - VRAM: 16 * 0.95 = 15.2 >= 2 * 4 = 8 ✓
        # - RAM: 24 * 0.90 = 21.6 >= 2 * 4 = 8 ✓
        self.assertTrue(result)
    
    @patch('src.ui.gradio_interface.get_available_memory_gb')
    @patch('src.ui.gradio_interface.get_gpu_vram_gb')
    @patch('src.ui.gradio_interface.estimate_model_memory_gb')
    def test_should_run_parallel_insufficient_vram(
        self, 
        mock_estimate, 
        mock_gpu, 
        mock_ram
    ):
        """Test parallel decision when VRAM is insufficient"""
        # Setup: 24GB RAM, 8GB VRAM, 4GB model
        mock_ram.return_value = 24.0
        mock_gpu.return_value = 8.0
        mock_estimate.return_value = 4.0
        
        configured_models = ["llama3"]
        result = self.ui._should_run_parallel(configured_models)
        
        # Should NOT run parallel:
        # - VRAM: 8 * 0.95 = 7.6 < 2 * 4 = 8 ✗
        self.assertFalse(result)
    
    @patch('src.ui.gradio_interface.get_available_memory_gb')
    @patch('src.ui.gradio_interface.get_gpu_vram_gb')
    @patch('src.ui.gradio_interface.estimate_model_memory_gb')
    def test_should_run_parallel_insufficient_ram(
        self, 
        mock_estimate, 
        mock_gpu, 
        mock_ram
    ):
        """Test parallel decision when RAM is insufficient"""
        # Setup: 8GB RAM, 16GB VRAM, 4GB model
        mock_ram.return_value = 8.0
        mock_gpu.return_value = 16.0
        mock_estimate.return_value = 4.0
        
        configured_models = ["llama3"]
        result = self.ui._should_run_parallel(configured_models)
        
        # Should NOT run parallel:
        # - RAM: 8 * 0.90 = 7.2 < 2 * 4 = 8 ✗
        self.assertFalse(result)
    
    @patch('src.ui.gradio_interface.get_available_memory_gb')
    @patch('src.ui.gradio_interface.get_gpu_vram_gb')
    def test_should_run_parallel_no_gpu(self, mock_gpu, mock_ram):
        """Test parallel decision when no GPU is available"""
        mock_ram.return_value = 24.0
        mock_gpu.return_value = 0.0  # No GPU
        
        configured_models = ["llama3"]
        result = self.ui._should_run_parallel(configured_models)
        
        # Should NOT run parallel: no GPU
        self.assertFalse(result)
    
    def test_should_run_parallel_empty_models(self):
        """Test parallel decision with no models configured"""
        result = self.ui._should_run_parallel([])
        self.assertFalse(result)
    
    # ========== Auto-Summarization Tests ==========
    
    def test_auto_generate_summary_no_model_configured(self):
        """Test auto-summary when no summarization model is configured"""
        self.ui.saved_model_config = {}
        
        result = self.ui._auto_generate_summary()
        
        self.assertIsNone(result)
    
    def test_auto_generate_summary_invalid_model_selection(self):
        """Test auto-summary with invalid model selection"""
        self.ui.saved_model_config = {
            "summarization_model": "--- None (Skip) ---"
        }
        
        result = self.ui._auto_generate_summary()
        
        self.assertIsNone(result)
    
    def test_auto_generate_summary_no_responses(self):
        """Test auto-summary when no responses are available"""
        self.ui.saved_model_config = {"summarization_model": "llama3"}
        self.ui.tournament_manager.get_last_batch_responses.return_value = []
        
        result = self.ui._auto_generate_summary()
        
        self.assertIsNone(result)
    
    @patch('src.ui.gradio_interface.ChatOllama')
    def test_auto_generate_summary_success(self, mock_chat_ollama):
        """Test successful auto-summarization"""
        # Setup
        self.ui.saved_model_config = {"summarization_model": "llama3"}
        
        mock_responses = [
            InstanceResponse(
                instance_id="instance_1",
                instance_name="Instance 1",
                model_name="llama3",
                response_text="Response 1",
                latency_seconds=1.0,
                success=True
            ),
            InstanceResponse(
                instance_id="instance_2",
                instance_name="Instance 2",
                model_name="mistral",
                response_text="Response 2",
                latency_seconds=1.5,
                success=True
            )
        ]
        
        self.ui.tournament_manager.get_last_batch_responses.return_value = mock_responses
        self.ui.session_history = [{"prompt": "test"}]
        
        # Mock the LLM response
        mock_llm = MagicMock()
        mock_result = MagicMock()
        mock_result.content = "This is a summary of the responses."
        mock_llm.invoke.return_value = mock_result
        mock_chat_ollama.return_value = mock_llm
        
        result = self.ui._auto_generate_summary()
        
        # Assertions
        self.assertIsNotNone(result)
        self.assertIn("llama3", result)
        self.assertIn("This is a summary", result)
        self.assertIn("summary", self.ui.session_history[-1])
    
    @patch('src.ui.gradio_interface.ChatOllama')
    def test_auto_generate_summary_error_handling(self, mock_chat_ollama):
        """Test auto-summary error handling"""
        # Setup
        self.ui.saved_model_config = {"summarization_model": "llama3"}
        
        mock_responses = [
            InstanceResponse(
                instance_id="instance_1",
                instance_name="Instance 1",
                model_name="llama3",
                response_text="Response 1",
                latency_seconds=1.0,
                success=True
            )
        ]
        
        self.ui.tournament_manager.get_last_batch_responses.return_value = mock_responses
        
        # Mock the LLM to raise an exception
        mock_llm = MagicMock()
        mock_llm.invoke.side_effect = Exception("Ollama error")
        mock_chat_ollama.return_value = mock_llm
        
        result = self.ui._auto_generate_summary()
        
        # Should return None on error
        self.assertIsNone(result)
    
    def test_auto_generate_summary_filters_failed_responses(self):
        """Test that auto-summary only includes successful responses"""
        self.ui.saved_model_config = {"summarization_model": "llama3"}
        
        mock_responses = [
            InstanceResponse(
                instance_id="instance_1",
                instance_name="Instance 1",
                model_name="llama3",
                response_text="Response 1",
                latency_seconds=1.0,
                success=True
            ),
            InstanceResponse(
                instance_id="instance_2",
                instance_name="Instance 2",
                model_name="mistral",
                response_text="",
                latency_seconds=0.0,
                success=False,
                error_message="Failed"
            )
        ]
        
        self.ui.tournament_manager.get_last_batch_responses.return_value = mock_responses
        
        with patch('src.ui.gradio_interface.ChatOllama') as mock_chat:
            mock_llm = MagicMock()
            mock_result = MagicMock()
            mock_result.content = "Summary"
            mock_llm.invoke.return_value = mock_result
            mock_chat.return_value = mock_llm
            
            result = self.ui._auto_generate_summary()
            
            # Should only summarize 1 successful response
            self.assertIsNotNone(result)
            # Check that invoke was called with message containing only successful response
            call_args = mock_llm.invoke.call_args[0][0]
            messages_text = str(call_args)
            self.assertIn("Response 1", messages_text)
    
    # ========== Session Management Tests ==========
    
    def test_save_session_handler_empty_history(self):
        """Test saving session with no history"""
        self.ui.session_history = []
        
        result = self.ui.save_session_handler()
        
        self.assertIn("No session history", result)
    
    @patch('src.ui.gradio_interface.Path')
    @patch('builtins.open', new_callable=unittest.mock.mock_open)
    def test_save_session_handler_success(self, mock_open, mock_path):
        """Test successful session save"""
        self.ui.session_history = [
            {
                "timestamp": "2025-01-01T12:00:00",
                "prompt": "Test prompt",
                "responses": [
                    {
                        "instance_name": "Instance 1",
                        "model_name": "llama3",
                        "response_text": "Test response",
                        "latency_seconds": 1.0,
                        "success": True
                    }
                ]
            }
        ]
        
        result = self.ui.save_session_handler()
        
        self.assertIn("Session saved", result)
        self.assertIn("session_", result)
    
    # ========== Think Handler Tests ==========
    
    def test_think_handler_empty_prompt(self):
        """Test think handler with empty prompt"""
        generator = self.ui.think_handler("")
        result = next(generator)
        
        # Should return warning message for all instances
        self.assertIn("Please enter a prompt", result[0])
    
    def test_think_handler_no_instances_configured(self):
        """Test think handler when no instances are configured"""
        self.ui.tournament_manager.get_instance_status.return_value = {
            "instance_1": {"configured": False},
            "instance_2": {"configured": False},
            "instance_3": {"configured": False},
            "instance_4": {"configured": False},
            "instance_5": {"configured": False},
            "instance_6": {"configured": False}
        }
        
        generator = self.ui.think_handler("Test prompt")
        result = next(generator)
        
        self.assertIn("No instances configured", result[0])
    
    @patch.object(TournamentUI, '_should_run_parallel')
    @patch.object(TournamentUI, '_think_concurrent')
    def test_think_handler_routes_to_concurrent(
        self, 
        mock_concurrent, 
        mock_should_parallel
    ):
        """Test that think handler routes to concurrent mode when appropriate"""
        # Setup
        self.ui.tournament_manager.get_instance_status.return_value = {
            "instance_1": {"configured": True, "model_name": "llama3"}
        }
        mock_should_parallel.return_value = True
        mock_concurrent.return_value = iter([("result",)])
        
        # Execute
        generator = self.ui.think_handler("Test prompt")
        list(generator)  # Consume generator
        
        # Assert
        mock_concurrent.assert_called_once_with("Test prompt")
    
    @patch.object(TournamentUI, '_should_run_parallel')
    @patch.object(TournamentUI, '_think_batched')
    def test_think_handler_routes_to_batched(
        self, 
        mock_batched, 
        mock_should_parallel
    ):
        """Test that think handler routes to batched mode when appropriate"""
        # Setup
        self.ui.tournament_manager.get_instance_status.return_value = {
            "instance_1": {"configured": True, "model_name": "llama3"}
        }
        mock_should_parallel.return_value = False
        mock_batched.return_value = iter([("result",)])
        
        # Execute
        generator = self.ui.think_handler("Test prompt")
        list(generator)  # Consume generator
        
        # Assert
        mock_batched.assert_called_once_with("Test prompt")


if __name__ == '__main__':
    unittest.main()




