import unittest
import asyncio
from unittest.mock import patch, MagicMock, AsyncMock
from src.core.tournament_manager import TournamentManager, InstanceResponse

class TestTournamentManager(unittest.IsolatedAsyncioTestCase):
    
    def setUp(self):
        self.manager = TournamentManager()
        
    def test_initialization(self):
        self.assertEqual(len(self.manager.instances), 6)
        self.assertEqual(self.manager.instances[0].instance_id, "instance_1")
        self.assertEqual(len(self.manager._runnables), 6)
        
    @patch('src.core.tournament_manager.ChatOllama')
    def test_configure_instance(self, mock_chat_ollama):
        # Setup mock
        mock_runnable = MagicMock()
        mock_chat_ollama.return_value = mock_runnable
        
        # Execute
        success = self.manager.configure_instance("instance_1", "llama3", temperature=0.5)
        
        # Assert
        self.assertTrue(success)
        self.assertTrue(self.manager._configured["instance_1"])
        self.assertEqual(self.manager._runnables["instance_1"], mock_runnable)
        
        # Verify config params
        instance = self.manager.instances[0]
        self.assertEqual(instance.model_name, "llama3")
        self.assertEqual(instance.temperature, 0.5)
        
    @patch('src.core.tournament_manager.ChatOllama')
    def test_configure_all_instances(self, mock_chat_ollama):
        selections = {
            "instance_1": "llama3",
            "instance_2": "mistral"
        }
        prompts = {
            "instance_1": "System prompt 1"
        }
        
        results = self.manager.configure_all_instances(selections, prompts)
        
        self.assertTrue(results["instance_1"])
        self.assertTrue(results["instance_2"])
        self.assertEqual(self.manager.instances[0].system_prompt, "System prompt 1")
        
    async def test_query_single_instance_success(self):
        # Mock the runnable for instance 1
        mock_runnable = MagicMock()
        
        # Create a proper AsyncMock for ainvoke
        mock_ainvoke = AsyncMock()
        mock_response = MagicMock()
        mock_response.content = "Test response"
        mock_ainvoke.return_value = mock_response
        mock_runnable.ainvoke = mock_ainvoke
        
        # Manually configure manager state
        self.manager._runnables["instance_1"] = mock_runnable
        self.manager._configured["instance_1"] = True
        self.manager.instances[0].model_name = "llama3"
        
        # Execute
        response = await self.manager._query_single_instance("instance_1", "Hello")
        
        # Assert
        self.assertTrue(response.success)
        self.assertEqual(response.response_text, "Test response")
        self.assertEqual(response.model_name, "llama3")
        mock_ainvoke.assert_called_once()
        
    async def test_query_single_instance_error(self):
        # Mock runnable to raise error
        mock_runnable = MagicMock()
        mock_ainvoke = AsyncMock()
        mock_ainvoke.side_effect = Exception("Ollama error")
        mock_runnable.ainvoke = mock_ainvoke
        
        self.manager._runnables["instance_1"] = mock_runnable
        self.manager._configured["instance_1"] = True
        self.manager.instances[0].model_name = "llama3"
        
        # Execute
        response = await self.manager._query_single_instance("instance_1", "Hello")
        
        # Assert
        self.assertFalse(response.success)
        self.assertIn("Ollama error", response.error_message)

    async def test_query_instances_batched(self):
        # Mock _query_single_instance to return dummy responses
        async def mock_query(inst_id, prompt):
            return InstanceResponse(
                instance_id=inst_id,
                instance_name=inst_id,
                model_name="model",
                response_text=f"Response from {inst_id}",
                latency_seconds=0.1,
                success=True
            )
            
        self.manager._query_single_instance = mock_query
        
        # Mock unload and gc
        self.manager._unload_model_from_ollama = MagicMock()
        
        with patch('asyncio.sleep', new_callable=AsyncMock) as mock_sleep:
            # Execute
            responses = await self.manager.query_instances_batched("Hello", batch_size=2)
            
            # Assert
            self.assertEqual(len(responses), 6)

    @patch('src.core.tournament_manager.requests.post')
    def test_unload_model_from_ollama_success(self, mock_post):
        """Test successful model unloading"""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_post.return_value = mock_response
        
        result = self.manager._unload_model_from_ollama("llama3")
        
        self.assertTrue(result)
        mock_post.assert_called_once()
        args = mock_post.call_args[1]['json']
        self.assertEqual(args['model'], "llama3")
        self.assertEqual(args['keep_alive'], 0)
    
    @patch('src.core.tournament_manager.requests.post')
    def test_unload_model_from_ollama_failure(self, mock_post):
        """Test model unloading failure"""
        mock_post.side_effect = Exception("Connection failed")
        
        result = self.manager._unload_model_from_ollama("llama3")
        
        self.assertFalse(result)
    
    async def test_query_instances_batched_with_progress(self):
        """Test batched query with progress updates"""
        # Mock _query_single_instance
        async def mock_query(inst_id, prompt):
            return InstanceResponse(
                instance_id=inst_id,
                instance_name=inst_id,
                model_name="model",
                response_text=f"Response from {inst_id}",
                latency_seconds=0.1,
                success=True
            )
        
        self.manager._query_single_instance = mock_query
        self.manager._unload_model_from_ollama = MagicMock()
        
        with patch('asyncio.sleep', new_callable=AsyncMock):
            batches = []
            async for batch in self.manager.query_instances_batched_with_progress("Hello", batch_size=2):
                batches.append(batch)
            
            # Should have 3 batches (6 instances / batch_size=2)
            self.assertEqual(len(batches), 3)
            
            # Each batch should have 2 responses (except possibly the last)
            self.assertEqual(len(batches[0]), 2)
            self.assertEqual(len(batches[1]), 2)
            self.assertEqual(len(batches[2]), 2)
    
    def test_get_last_batch_responses_initial(self):
        """Test getting last batch responses before any queries"""
        responses = self.manager.get_last_batch_responses()
        
        # Should return list of 6 Nones
        self.assertEqual(len(responses), 6)
        self.assertTrue(all(r is None for r in responses))
    
    async def test_get_last_batch_responses_after_query(self):
        """Test getting last batch responses after a query"""
        # Mock query
        async def mock_query(inst_id, prompt):
            return InstanceResponse(
                instance_id=inst_id,
                instance_name=inst_id,
                model_name="model",
                response_text=f"Response from {inst_id}",
                latency_seconds=0.1,
                success=True
            )
        
        self.manager._query_single_instance = mock_query
        self.manager._unload_model_from_ollama = MagicMock()
        
        with patch('asyncio.sleep', new_callable=AsyncMock):
            # Execute batched with progress
            async for batch in self.manager.query_instances_batched_with_progress("Hello", batch_size=2):
                pass  # Just consume the generator
            
            # Get last responses
            responses = self.manager.get_last_batch_responses()
            
            # Should have 6 responses
            self.assertEqual(len(responses), 6)
            self.assertTrue(all(r is not None for r in responses))
            self.assertTrue(all(r.success for r in responses))
    
    async def test_query_single_instance_with_system_prompt(self):
        """Test querying instance with system prompt"""
        # Setup mock runnable
        mock_runnable = MagicMock()
        mock_ainvoke = AsyncMock()
        mock_response = MagicMock()
        mock_response.content = "Response with system prompt"
        mock_ainvoke.return_value = mock_response
        mock_runnable.ainvoke = mock_ainvoke
        
        # Configure instance with system prompt
        self.manager._runnables["instance_1"] = mock_runnable
        self.manager._configured["instance_1"] = True
        self.manager.instances[0].model_name = "llama3"
        self.manager.instances[0].system_prompt = "You are a helpful assistant."
        
        # Execute
        response = await self.manager._query_single_instance("instance_1", "Hello")
        
        # Assert
        self.assertTrue(response.success)
        self.assertEqual(response.response_text, "Response with system prompt")
        
        # Verify system prompt was included in messages
        mock_ainvoke.assert_called_once()
        messages = mock_ainvoke.call_args[0][0]
        self.assertEqual(len(messages), 2)  # SystemMessage + HumanMessage

if __name__ == '__main__':
    unittest.main()
