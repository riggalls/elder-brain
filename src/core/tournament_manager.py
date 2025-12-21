"""Tournament Manager for LangChain Ollama instances"""

import asyncio
import time
import gc
import requests
from typing import List, Dict, Optional, Any
from dataclasses import dataclass

from langchain_ollama import ChatOllama


@dataclass
class InstanceConfig:
    """Configuration for a single tournament instance"""
    instance_id: str
    instance_name: str
    model_name: Optional[str] = None
    base_url: str = "http://localhost:11434"
    temperature: float = 0.7
    system_prompt: Optional[str] = None
    
    
@dataclass
class InstanceResponse:
    """Response from a single instance"""
    instance_id: str
    instance_name: str
    model_name: str
    response_text: str
    latency_seconds: float
    success: bool
    error_message: Optional[str] = None


class TournamentManager:
    """
    Manages six independent LangChain ChatOllama Runnables for tournament-style comparison.
    
    Satisfies requirements:
    - FR1.1: Six independent LangChain Runnables
    - FR1.2: Dynamic model configuration
    - NFR2.1: Modular design for future enhancements
    """
    
    def __init__(self, base_url: str = "http://localhost:11434"):
        """
        Initialize tournament manager with 6 instances.
        
        Args:
            base_url: Base URL for Ollama server
        """
        self.base_url = base_url
        
        # FR1.1: Six independent instances
        self.instances: List[InstanceConfig] = [
            InstanceConfig(
                instance_id=f"instance_{i}",
                instance_name=f"Instance {i}",
                base_url=base_url
            )
            for i in range(1, 7)
        ]
        
        # Dictionary to hold configured Runnables
        self._runnables: Dict[str, Optional[ChatOllama]] = {
            inst.instance_id: None for inst in self.instances
        }
        
        # Track configuration status
        self._configured: Dict[str, bool] = {
            inst.instance_id: False for inst in self.instances
        }
        
        # Store last batch responses for summary statistics
        self._last_responses: List[Optional[InstanceResponse]] = [None] * 6
    
    def _unload_model_from_ollama(self, model_name: str) -> bool:
        """
        Tell Ollama to immediately unload a model from memory.
        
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
                    "keep_alive": 0  # Immediately unload
                },
                timeout=10
            )
            return response.status_code == 200
        except Exception as e:
            print(f"⚠️ Could not unload {model_name}: {e}")
            return False
    
    def configure_instance(
        self, 
        instance_id: str, 
        model_name: str,
        temperature: float = 0.7,
        system_prompt: Optional[str] = None
    ) -> bool:
        """
        Configure a specific instance with a model.
        
        Args:
            instance_id: ID of the instance to configure
            model_name: Name of the Ollama model to use
            temperature: Temperature parameter for generation
            system_prompt: Optional system prompt for this instance
            
        Returns:
            True if configuration successful
            
        Satisfies FR1.2: Dynamic model configuration
        """
        if instance_id not in self._runnables:
            raise ValueError(f"Invalid instance_id: {instance_id}")
        
        # Find the instance config
        instance_config = next(
            (inst for inst in self.instances if inst.instance_id == instance_id),
            None
        )
        
        if not instance_config:
            return False
        
        # Update configuration
        instance_config.model_name = model_name
        instance_config.temperature = temperature
        instance_config.system_prompt = system_prompt
        
        try:
            # Create LangChain ChatOllama Runnable with explicit model parameters
            runnable = ChatOllama(
                model=model_name,
                base_url=self.base_url,
                temperature=temperature,
                num_ctx=2048,  # Reduced for memory-constrained systems (was 4096)
                num_predict=2048,  # Allow full responses without being too long
                repeat_penalty=1.1,
            )
            
            self._runnables[instance_id] = runnable
            self._configured[instance_id] = True
            
            return True
            
        except Exception as e:
            print(f"Error configuring {instance_id}: {e}")
            self._configured[instance_id] = False
            return False
    
    def configure_all_instances(
        self, 
        model_selections: Dict[str, str],
        system_prompts: Optional[Dict[str, str]] = None
    ) -> Dict[str, bool]:
        """
        Configure all instances at once.
        
        Args:
            model_selections: Dictionary mapping instance_id to model_name
            system_prompts: Optional dictionary mapping instance_id to system_prompt
            
        Returns:
            Dictionary mapping instance_id to success status
            
        Satisfies FR2.3: Single configuration action
        """
        results = {}
        
        for instance_id, model_name in model_selections.items():
            if model_name:  # Only configure if model is selected
                # Get system prompt for this instance if provided
                system_prompt = None
                if system_prompts and instance_id in system_prompts:
                    system_prompt = system_prompts[instance_id]
                
                success = self.configure_instance(instance_id, model_name, system_prompt=system_prompt)
                results[instance_id] = success
            else:
                results[instance_id] = False
        
        return results
    
    def get_instance_status(self) -> Dict[str, Dict[str, Any]]:
        """
        Get status of all instances.
        
        Returns:
            Dictionary with instance status information
            
        Satisfies UIR1.2: Readiness status indicator
        """
        status = {}
        
        for instance in self.instances:
            inst_id = instance.instance_id
            status[inst_id] = {
                'instance_name': instance.instance_name,
                'model_name': instance.model_name or "Not configured",
                'configured': self._configured[inst_id],
                'ready': self._runnables[inst_id] is not None
            }
        
        return status
    
    async def _query_single_instance(
        self, 
        instance_id: str, 
        prompt: str
    ) -> InstanceResponse:
        """
        Query a single instance asynchronously.
        
        Args:
            instance_id: ID of instance to query
            prompt: User prompt
            
        Returns:
            InstanceResponse with result or error
            
        Satisfies NFR3.1: Graceful error handling
        """
        instance_config = next(
            (inst for inst in self.instances if inst.instance_id == instance_id),
            None
        )
        
        if not instance_config or not self._runnables[instance_id]:
            return InstanceResponse(
                instance_id=instance_id,
                instance_name=instance_config.instance_name if instance_config else "Unknown",
                model_name="Not configured",
                response_text="",
                latency_seconds=0.0,
                success=False,
                error_message="Instance not configured"
            )
        
        runnable = self._runnables[instance_id]
        
        try:
            # FR4.4: Measure latency
            start_time = time.time()
            
            # FR3.3: Use async methods (ainvoke)
            # If system prompt is configured, send it as a system message
            if instance_config.system_prompt and instance_config.system_prompt.strip():
                from langchain_core.messages import HumanMessage, SystemMessage
                messages = [
                    SystemMessage(content=instance_config.system_prompt),
                    HumanMessage(content=prompt)
                ]
                response = await runnable.ainvoke(messages)
            else:
                # No system prompt, send prompt directly
                response = await runnable.ainvoke(prompt)
            
            end_time = time.time()
            latency = end_time - start_time
            
            # Extract response text
            response_text = response.content if hasattr(response, 'content') else str(response)
            
            return InstanceResponse(
                instance_id=instance_id,
                instance_name=instance_config.instance_name,
                model_name=instance_config.model_name,
                response_text=response_text,
                latency_seconds=latency,
                success=True,
                error_message=None
            )
            
        except Exception as e:
            # NFR3.1: Handle failures gracefully
            return InstanceResponse(
                instance_id=instance_id,
                instance_name=instance_config.instance_name,
                model_name=instance_config.model_name or "Unknown",
                response_text="",
                latency_seconds=0.0,
                success=False,
                error_message=str(e)
            )
    
    async def query_all_instances(self, prompt: str) -> List[InstanceResponse]:
        """
        Send the same prompt to all configured instances concurrently.
        
        Args:
            prompt: User prompt to send to all instances
            
        Returns:
            List of InstanceResponse objects
            
        Satisfies:
        - FR3.3: Async simultaneous query execution
        - FR4.1: Collect all responses
        - NFR1.1: Asynchronous programming for concurrency
        """
        # FR3.3: Simultaneously send to all instances
        tasks = [
            self._query_single_instance(inst.instance_id, prompt)
            for inst in self.instances
        ]
        
        # Execute all queries concurrently
        responses = await asyncio.gather(*tasks)
        
        # Track last responses for downstream summarization/feedback flows
        self._last_responses = list(responses)
        
        return self._last_responses
    
    def query_all_instances_sync(self, prompt: str) -> List[InstanceResponse]:
        """
        Synchronous wrapper for async query_all_instances.
        Windows/Gradio compatible - handles event loop properly.
        
        Args:
            prompt: User prompt
            
        Returns:
            List of InstanceResponse objects
        """
        try:
            # Try to get the existing event loop
            loop = asyncio.get_event_loop()
            if loop.is_closed():
                # If closed, create a new one
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
        except RuntimeError:
            # No event loop exists, create one
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        
        # Run the async function in the event loop
        return loop.run_until_complete(self.query_all_instances(prompt))
    
    async def query_instances_batched(self, prompt: str, batch_size: int = 2) -> List[InstanceResponse]:
        """
        Send the same prompt to all configured instances in batches with memory clearing.
        
        This method processes instances in batches (default 2 at a time), clearing memory
        between batches to ensure maximum resources are available for each batch.
        
        Args:
            prompt: User prompt to send to all instances
            batch_size: Number of instances to process simultaneously (default: 2)
            
        Returns:
            List of InstanceResponse objects (in order of instance_id)
            
        Memory Management:
        - Runs batch 1: instances 1-2
        - Clears memory and waits
        - Runs batch 2: instances 3-4
        - Clears memory and waits
        - Runs batch 3: instances 5-6
        """
        all_responses = []
        
        # Group instances into batches
        total_instances = len(self.instances)
        
        for batch_start in range(0, total_instances, batch_size):
            batch_end = min(batch_start + batch_size, total_instances)
            batch_instances = self.instances[batch_start:batch_end]
            
            try:
                print(f"🔄 Processing batch: Instances {batch_start + 1}-{batch_end}")
            except UnicodeEncodeError:
                print(f"Processing batch: Instances {batch_start + 1}-{batch_end}")
            
            # Query only the instances in this batch
            batch_tasks = [
                self._query_single_instance(inst.instance_id, prompt)
                for inst in batch_instances
            ]
            
            # Execute batch concurrently
            batch_responses = await asyncio.gather(*batch_tasks)
            all_responses.extend(batch_responses)
            
            # Clear memory after each batch (except the last one)
            if batch_end < total_instances:
                try:
                    print(f"🧹 Clearing memory after batch {batch_start // batch_size + 1}...")
                except UnicodeEncodeError:
                    print(f"Clearing memory after batch {batch_start // batch_size + 1}...")
                
                # Force garbage collection
                gc.collect()
                
                # Small delay to ensure memory is freed
                await asyncio.sleep(0.5)
                
                try:
                    print(f"✅ Memory cleared, ready for next batch")
                except UnicodeEncodeError:
                    print(f"Memory cleared, ready for next batch")
        
        try:
            print(f"✅ All batches completed")
        except UnicodeEncodeError:
            print(f"All batches completed")
        return all_responses
    
    def query_instances_batched_sync(self, prompt: str, batch_size: int = 2) -> List[InstanceResponse]:
        """
        Synchronous wrapper for async query_instances_batched.
        Windows/Gradio compatible - handles event loop properly.
        
        Args:
            prompt: User prompt
            batch_size: Number of instances to process simultaneously (default: 2)
            
        Returns:
            List of InstanceResponse objects
        """
        try:
            # Try to get the existing event loop
            loop = asyncio.get_event_loop()
            if loop.is_closed():
                # If closed, create a new one
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
        except RuntimeError:
            # No event loop exists, create one
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        
        # Run the async function in the event loop
        return loop.run_until_complete(self.query_instances_batched(prompt, batch_size))
    
    async def query_instances_batched_with_progress(self, prompt: str, batch_size: int = 2):
        """
        Send prompts to instances in batches, yielding results after each batch completes.
        
        This generator method yields batch results as they complete, enabling progressive
        UI updates. Memory is cleared between batches.
        
        Args:
            prompt: User prompt to send to all instances
            batch_size: Number of instances to process simultaneously (default: 2)
            
        Yields:
            List[InstanceResponse] for each completed batch
            
        Memory Management:
        - Runs batch, yields results immediately
        - Clears memory before next batch
        """
        # Reset last responses tracker
        self._last_responses = [None] * 6
        
        # Group instances into batches
        total_instances = len(self.instances)
        
        for batch_start in range(0, total_instances, batch_size):
            batch_end = min(batch_start + batch_size, total_instances)
            batch_instances = self.instances[batch_start:batch_end]
            
            try:
                print(f"🔄 Processing batch: Instances {batch_start + 1}-{batch_end}")
            except UnicodeEncodeError:
                print(f"Processing batch: Instances {batch_start + 1}-{batch_end}")
            
            # Query only the instances in this batch
            batch_tasks = [
                self._query_single_instance(inst.instance_id, prompt)
                for inst in batch_instances
            ]
            
            # Execute batch concurrently
            batch_responses = await asyncio.gather(*batch_tasks)
            
            # Store responses for later stats
            for response in batch_responses:
                instance_index = int(response.instance_id.split('_')[1]) - 1
                self._last_responses[instance_index] = response
            
            # Yield batch results for UI update
            yield batch_responses
            
            # Clear memory after each batch (except the last one)
            if batch_end < total_instances:
                try:
                    print(f"🧹 Clearing memory after batch {batch_start // batch_size + 1}...")
                except UnicodeEncodeError:
                    print(f"Clearing memory after batch {batch_start // batch_size + 1}...")
                
                # PRE-CALCULATION: Identify models needed for the NEXT batch
                next_batch_end_calc = min(batch_end + batch_size, total_instances)
                next_batch_instances = self.instances[batch_end:next_batch_end_calc]
                next_batch_models = {inst.model_name for inst in next_batch_instances if inst.model_name}
                
                # CRITICAL: Unload models from Ollama to free actual memory
                for inst in batch_instances:
                    if inst.model_name and self._configured.get(inst.instance_id):
                        # OPTIMIZATION: Only unload if NOT needed in next batch
                        if inst.model_name in next_batch_models:
                            print(f"   ♻️ Keeping {inst.model_name} loaded for next batch...")
                        else:
                            print(f"   Unloading {inst.model_name} from Ollama...")
                            self._unload_model_from_ollama(inst.model_name)
                
                # Force garbage collection of Python objects
                gc.collect()
                
                # Small delay to ensure Ollama processes the unload
                await asyncio.sleep(1.0)
                
                try:
                    print(f"✅ Memory cleared, ready for next batch")
                except UnicodeEncodeError:
                    print(f"Memory cleared, ready for next batch")
        
        try:
            print(f"✅ All batches completed")
        except UnicodeEncodeError:
            print(f"All batches completed")
    
    def query_instances_batched_with_progress_sync(self, prompt: str, batch_size: int = 2):
        """
        Synchronous generator wrapper for async query_instances_batched_with_progress.
        Windows/Gradio compatible - handles event loop properly.
        
        Args:
            prompt: User prompt
            batch_size: Number of instances to process simultaneously (default: 2)
            
        Yields:
            List[InstanceResponse] for each completed batch
        """
        try:
            # Try to get the existing event loop
            loop = asyncio.get_event_loop()
            if loop.is_closed():
                # If closed, create a new one
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
        except RuntimeError:
            # No event loop exists, create one
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        
        # Create async generator
        async_gen = self.query_instances_batched_with_progress(prompt, batch_size)
        
        # Run and yield results synchronously
        while True:
            try:
                batch_result = loop.run_until_complete(async_gen.__anext__())
                yield batch_result
            except StopAsyncIteration:
                break
    
    def get_last_batch_responses(self) -> List[Optional[InstanceResponse]]:
        """
        Get the responses from the last batch execution.
        
        Returns:
            List of InstanceResponse objects (may contain None for unconfigured instances)
        """
        return self._last_responses



