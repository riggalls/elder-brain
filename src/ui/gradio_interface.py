"""Gradio UI for Elder Brain Tournament Stack"""

import gradio as gr
from typing import List, Tuple, Dict, Any, Optional

from ..core.tournament_manager import TournamentManager, InstanceResponse
from ..utils.ollama_helper import OllamaHelper
from ..utils.model_info import estimate_total_memory_needed, estimate_model_memory_gb
from ..utils.system_info import get_available_memory_gb, format_memory_info


class TournamentUI:
    """
    Gradio interface for the tournament stack.
    
    Satisfies all UI requirements (UIR):
    - UIR1.1: Four distinct configuration sections
    - UIR1.2: Model selection dropdowns with status indicators
    - UIR1.3: Single "Configure Instances" button
    - UIR2.1: Prompt text area and "Think" button
    - UIR3.1: Four-column comparison view
    - UIR3.2: Status indicators and results display
    """
    
    def __init__(self, base_url: str = "http://localhost:11434"):
        """Initialize the UI with tournament manager and Ollama helper"""
        self.tournament_manager = TournamentManager(base_url=base_url)
        self.ollama_helper = OllamaHelper(base_url=base_url)
        self.available_models: List[str] = []
        
        # Auto-load models on initialization
        try:
            self.available_models = self.ollama_helper.list_models()
            # Add "None" option for dropdowns
            self.available_models_with_none = ["--- None (Skip) ---"] + self.available_models
            print(f"✅ Auto-loaded {len(self.available_models)} models: {', '.join(self.available_models)}")
        except Exception as e:
            print(f"⚠️  Could not auto-load models: {e}")
            self.available_models = []
            self.available_models_with_none = ["--- None (Skip) ---"]
    
    def load_available_models(self) -> Tuple[List[str], str]:
        """
        Load available models from Ollama server.
        
        Satisfies FR2.1: Retrieve and list available models
        
        Returns:
            Tuple of (model list with None option, status message)
        """
        try:
            models = self.ollama_helper.list_models()
            if not models:
                msg = "⚠️  No models found! Please run: ollama pull llama3"
                return (["--- None (Skip) ---", "No models available"], msg)
            
            self.available_models = models
            # Add "None" option at the beginning
            models_with_none = ["--- None (Skip) ---"] + models
            
            msg = f"✅ Loaded {len(models)} models successfully!"
            print(f"   Models: {', '.join(models)}")
            return (models_with_none, msg)
            
        except Exception as e:
            error_msg = f"❌ Error connecting to Ollama: {str(e)}"
            print(f"   {error_msg}")
            print("   Make sure Ollama is running: ollama serve")
            return (["--- None (Skip) ---", f"Error: {str(e)}"], error_msg)
    
    def configure_instances_handler(
        self,
        model1: str,
        model2: str,
        model3: str,
        model4: str,
        model5: str,
        model6: str,
        sysprompt1: str,
        sysprompt2: str,
        sysprompt3: str,
        sysprompt4: str,
        sysprompt5: str,
        sysprompt6: str
    ) -> Tuple[str, str, str, str, str, str, str, str]:
        """
        Handle the "Configure Instances" button click.
        
        Args:
            model1-6: Selected model names for each instance (or "--- None (Skip) ---")
            sysprompt1-6: System prompts for each instance (optional)
            
        Returns:
            Tuple of status messages for each instance + overall status + memory status
            
        Satisfies FR2.3: Single button to finalize all assignments
        """
        # Helper function to check if a model selection is valid
        def is_valid_model(model: str) -> bool:
            return (model and 
                    not model.startswith("---") and 
                    not model.startswith("No models") and 
                    not model.startswith("Error"))
        
        # Only configure instances with valid model selections
        model_selections = {
            "instance_1": model1 if is_valid_model(model1) else None,
            "instance_2": model2 if is_valid_model(model2) else None,
            "instance_3": model3 if is_valid_model(model3) else None,
            "instance_4": model4 if is_valid_model(model4) else None,
            "instance_5": model5 if is_valid_model(model5) else None,
            "instance_6": model6 if is_valid_model(model6) else None
        }
        
        # Collect system prompts (only non-empty ones)
        system_prompts = {
            "instance_1": sysprompt1 if sysprompt1 and sysprompt1.strip() else None,
            "instance_2": sysprompt2 if sysprompt2 and sysprompt2.strip() else None,
            "instance_3": sysprompt3 if sysprompt3 and sysprompt3.strip() else None,
            "instance_4": sysprompt4 if sysprompt4 and sysprompt4.strip() else None,
            "instance_5": sysprompt5 if sysprompt5 and sysprompt5.strip() else None,
            "instance_6": sysprompt6 if sysprompt6 and sysprompt6.strip() else None
        }
        
        # Check memory requirements
        selected_models = [m for m in model_selections.values() if m]
        estimated_memory = estimate_total_memory_needed(selected_models)
        available_memory = get_available_memory_gb()
        
        # Configure all instances with system prompts
        results = self.tournament_manager.configure_all_instances(model_selections, system_prompts)
        
        # Generate status messages
        statuses = []
        for i in range(1, 7):
            inst_id = f"instance_{i}"
            model = model_selections[inst_id]
            success = results.get(inst_id, False)
            
            if success:
                status = f"✅ Instance {i}: {model} - Ready"
            elif not model or model.startswith("No models") or model.startswith("Error"):
                status = f"⚠️ Instance {i}: Not configured (no model selected)"
            else:
                status = f"❌ Instance {i}: {model} - Configuration failed"
            
            statuses.append(status)
        
        # Overall status with memory warning
        configured_count = sum(1 for r in results.values() if r)
        skipped_count = 6 - len(selected_models)
        
        if configured_count == 0:
            overall = "⚠️ No instances configured. Please select models (not '--- None (Skip) ---')."
        elif configured_count == len(selected_models):
            memory_str = f" (~{estimated_memory:.1f} GB)" if estimated_memory > 0 else ""
            
            if estimated_memory > 12.0:
                overall = (
                    f"✅ {configured_count} instance(s) configured{memory_str}. "
                    f"⚠️ WARNING: May exceed available RAM. "
                    f"Consider skipping more instances or using smaller models."
                )
            else:
                skip_msg = f", {skipped_count} skipped" if skipped_count > 0 else ""
                overall = f"✅ {configured_count} instance(s) configured{skip_msg}{memory_str}. Ready to think!"
        else:
            overall = "⚠️ Some instances failed to configure. Check status above."
        
        # Simple memory status
        memory_status = f"💾 Available: {available_memory:.1f} GB | {len(selected_models)} model(s): ~{estimated_memory:.1f} GB"
        
        return tuple(statuses + [overall, memory_status])
    
    def think_handler(
        self, 
        prompt: str,
        run_concurrent: bool
    ):
        """
        Handle the "Think" button click - send prompt to all instances.
        
        Args:
            prompt: User's question/prompt
            run_concurrent: If True, run all instances at once; if False, run in batches
            
        Yields:
            Tuple of responses for each instance + status message
            
        Satisfies:
        - FR3.2: Think button initiates prompt submission
        - FR3.3: Concurrent or batched query execution (user's choice)
        - FR4.1-FR4.4: Collect, display, and label all responses with latency
        - Memory management: Clears memory between batches when in batch mode
        - Progressive UI updates: Shows results immediately after each batch (batch mode only)
        """
        if not prompt or not prompt.strip():
            empty = "⚠️ Please enter a prompt first"
            yield (empty, empty, empty, empty, empty, empty, empty)
            return
        
        # Check if any instances are configured
        status = self.tournament_manager.get_instance_status()
        configured_count = sum(1 for s in status.values() if s['configured'])
        
        if configured_count == 0:
            no_config = "❌ No instances configured. Please configure instances first."
            yield (no_config, no_config, no_config, no_config, no_config, no_config, no_config)
            return
        
        # Route to appropriate execution method based on checkbox
        if run_concurrent:
            # Run all instances at once (original behavior)
            yield from self._think_concurrent(prompt)
        else:
            # Run in batches with progressive updates (new behavior)
            yield from self._think_batched(prompt)
    
    def _think_concurrent(self, prompt: str):
        """
        Run all instances concurrently (all at once).
        Faster but uses more memory.
        
        Args:
            prompt: User's question/prompt
            
        Yields:
            Single tuple with all responses at once
        """
        try:
            responses = self.tournament_manager.query_all_instances_sync(prompt)
        except Exception as e:
            error_msg = f"❌ Error during execution: {str(e)}"
            yield (error_msg, error_msg, error_msg, error_msg, error_msg, error_msg, error_msg)
            return
        
        # Format responses for display
        formatted_responses = []
        
        for response in responses:
            if response.success:
                formatted = (
                    f"**{response.instance_name}**\n"
                    f"**Model:** {response.model_name}\n"
                    f"**Latency:** {response.latency_seconds:.2f}s\n\n"
                    f"**Response:**\n{response.response_text}"
                )
            else:
                formatted = (
                    f"**{response.instance_name}**\n"
                    f"**Model:** {response.model_name}\n"
                    f"**Status:** ❌ Failed\n\n"
                    f"**Error:** {response.error_message or 'Unknown error'}"
                )
            
            formatted_responses.append(formatted)
        
        # Calculate summary stats
        successful = [r for r in responses if r.success]
        if successful:
            avg_latency = sum(r.latency_seconds for r in successful) / len(successful)
            fastest = min(successful, key=lambda r: r.latency_seconds)
            summary = (
                f"✅ Completed {len(successful)}/6 instances (concurrent mode)\n"
                f"⚡ Fastest: {fastest.instance_name} ({fastest.latency_seconds:.2f}s)\n"
                f"📊 Average latency: {avg_latency:.2f}s"
            )
        else:
            summary = "❌ All instances failed"
        
        yield tuple(formatted_responses + [summary])
    
    def _think_batched(self, prompt: str):
        """
        Run instances in batches of 2 with progressive updates.
        Slower but more memory-efficient with progressive UI updates.
        
        Args:
            prompt: User's question/prompt
            
        Yields:
            Multiple tuples as each batch completes
        """
        # Initialize response placeholders
        all_formatted_responses = [
            "⏳ Waiting...",
            "⏳ Waiting...",
            "⏳ Waiting...",
            "⏳ Waiting...",
            "⏳ Waiting...",
            "⏳ Waiting..."
        ]
        
        # Send to instances in batches of 2 with progressive updates
        try:
            # Use the batched method that yields after each batch
            for batch_num, batch_responses in enumerate(
                self.tournament_manager.query_instances_batched_with_progress_sync(prompt, batch_size=2),
                start=1
            ):
                # Format and update responses for this batch
                for response in batch_responses:
                    # Get the instance index (0-5)
                    instance_index = int(response.instance_id.split('_')[1]) - 1
                    
                    # Format the response
                    if response.success:
                        formatted = (
                            f"**{response.instance_name}**\n"
                            f"**Model:** {response.model_name}\n"
                            f"**Latency:** {response.latency_seconds:.2f}s\n\n"
                            f"**Response:**\n{response.response_text}"
                        )
                    else:
                        formatted = (
                            f"**{response.instance_name}**\n"
                            f"**Model:** {response.model_name}\n"
                            f"**Status:** ❌ Failed\n\n"
                            f"**Error:** {response.error_message or 'Unknown error'}"
                        )
                    
                    all_formatted_responses[instance_index] = formatted
                
                # Calculate summary for completed instances
                completed_count = sum(1 for r in all_formatted_responses if not r.startswith("⏳"))
                summary = [
                    f"✅ Batch {batch_num} completed | {completed_count}/6 instances done | Processing..."
                ]
                
                # Yield current state to update UI
                yield tuple(all_formatted_responses + ["\n".join(summary)])
            
            # Final summary after all batches complete
            # Collect all actual responses for stats
            all_responses = self.tournament_manager.get_last_batch_responses()
            non_null_responses = [r for r in all_responses if r]
            successful = [r for r in non_null_responses if r.success]
            
            if successful:
                avg_latency = sum(r.latency_seconds for r in successful) / len(successful)
                fastest = min(successful, key=lambda r: r.latency_seconds)
                
                final_summary = (
                    f"✅ All batches completed! {len(successful)}/6 instances\n"
                    f"⚡ Fastest: {fastest.instance_name} ({fastest.latency_seconds:.2f}s)\n"
                    f"📊 Average latency: {avg_latency:.2f}s"
                )
            else:
                final_summary = "✅ All batches completed (check individual results for errors)"
            
            yield tuple(all_formatted_responses + [final_summary])
            
        except Exception as e:
            error_msg = f"❌ Error during execution: {str(e)}"
            yield (error_msg, error_msg, error_msg, error_msg, error_msg, error_msg, error_msg)

    def create_interface(self) -> gr.Blocks:
        """
        Create the complete Gradio interface.
        
        Returns:
            Gradio Blocks interface
            
        Satisfies all UI requirements
        """
        with gr.Blocks(
            title="Elder Brain - Tournament Stack",
            theme=gr.themes.Soft(
                primary_hue="purple",
                secondary_hue="purple"
            )
        ) as interface:
            
            gr.Markdown(
                """
                # 🧠 Elder Brain - LangChain Ollama Tournament Stack
                """
            )
            
            # UIR1.1 & UIR1.2: Four distinct configuration sections with dropdowns
            with gr.Row():
                gr.Markdown(
                    """
                    ## ⚙️ Instance Configuration
                    
                    **Tip**: Select **"--- None (Skip) ---"** to skip an instance and conserve memory.
                    **Recommended: Use only 1-2 models** to avoid memory errors. Watch the memory estimate below!
                    """
                )
            
            # Model loading section
            with gr.Row():
                # Load models button
                load_models_btn = gr.Button(
                    "🔄 Refresh Models",
                    variant="primary",
                    size="lg"
                )
            
            with gr.Row():
                load_status = gr.Textbox(
                    label="Model Loading Status",
                    value=f"✅ {len(self.available_models)} models loaded (Select '--- None (Skip) ---' to conserve memory)" if self.available_models else "Click 'Refresh Models' to load",
                    interactive=False
                )
                # Get available memory at startup
                available_mem = get_available_memory_gb()
                memory_estimate = gr.Textbox(
                    label="💾 Estimated Memory Usage",
                    value=f"💾 Available: {available_mem:.1f} GB | No models selected yet",
                    interactive=False
                )
            
            gr.Markdown("---")  # Visual separator
            
            # FR2.2 & UIR1.2: Instance dropdowns paired with status boxes
            with gr.Row():
                model_dropdown_1 = gr.Dropdown(
                    label="Instance 1 - Model Selection",
                    choices=self.available_models_with_none,
                    value="--- None (Skip) ---",
                    interactive=True
                )
                system_prompt_1 = gr.Textbox(
                    label="Instance 1 - System Prompt",
                    lines=4,
                    max_lines=4,
                    interactive=True
                )
                status_1 = gr.Textbox(
                    label="Instance 1 Status",
                    value="⚪ Not configured",
                    interactive=False
                )
            
            with gr.Row():
                model_dropdown_2 = gr.Dropdown(
                    label="Instance 2 - Model Selection",
                    choices=self.available_models_with_none,
                    value="--- None (Skip) ---",
                    interactive=True
                )
                system_prompt_2 = gr.Textbox(
                    label="Instance 2 - System Prompt",
                    lines=4,
                    max_lines=4,
                    interactive=True
                )
                status_2 = gr.Textbox(
                    label="Instance 2 Status",
                    value="⚪ Not configured",
                    interactive=False
                )
            
            with gr.Row():
                model_dropdown_3 = gr.Dropdown(
                    label="Instance 3 - Model Selection",
                    choices=self.available_models_with_none,
                    value="--- None (Skip) ---",
                    interactive=True
                )
                system_prompt_3 = gr.Textbox(
                    label="Instance 3 - System Prompt",
                    lines=4,
                    max_lines=4,
                    interactive=True
                )
                status_3 = gr.Textbox(
                    label="Instance 3 Status",
                    value="⚪ Not configured",
                    interactive=False
                )
            
            with gr.Row():
                model_dropdown_4 = gr.Dropdown(
                    label="Instance 4 - Model Selection",
                    choices=self.available_models_with_none,
                    value="--- None (Skip) ---",
                    interactive=True
                )
                system_prompt_4 = gr.Textbox(
                    label="Instance 4 - System Prompt",
                    lines=4,
                    max_lines=4,
                    interactive=True
                )
                status_4 = gr.Textbox(
                    label="Instance 4 Status",
                    value="⚪ Not configured",
                    interactive=False
                )
            
            with gr.Row():
                model_dropdown_5 = gr.Dropdown(
                    label="Instance 5 - Model Selection",
                    choices=self.available_models_with_none,
                    value="--- None (Skip) ---",
                    interactive=True
                )
                system_prompt_5 = gr.Textbox(
                    label="Instance 5 - System Prompt",
                    lines=4,
                    max_lines=4,
                    interactive=True
                )
                status_5 = gr.Textbox(
                    label="Instance 5 Status",
                    value="⚪ Not configured",
                    interactive=False
                )
            
            with gr.Row():
                model_dropdown_6 = gr.Dropdown(
                    label="Instance 6 - Model Selection",
                    choices=self.available_models_with_none,
                    value="--- None (Skip) ---",
                    interactive=True
                )
                system_prompt_6 = gr.Textbox(
                    label="Instance 6 - System Prompt",
                    lines=4,
                    max_lines=4,
                    interactive=True
                )
                status_6 = gr.Textbox(
                    label="Instance 6 Status",
                    value="⚪ Not configured",
                    interactive=False
                )
            
            # UIR1.3: Single "Configure Instances" button
            with gr.Row():
                configure_btn = gr.Button(
                    "🎯 Configure Instances",
                    variant="primary",
                    size="lg"
                )
                overall_status = gr.Textbox(
                    label="Configuration Status",
                    value="⚪ Instances not configured",
                    interactive=False,
                    scale=2
                )
            
            gr.Markdown("---")
            
            # UIR2.1: Prompt area and Think button
            with gr.Row():
                gr.Markdown("## 💭 Prompt")
            
            with gr.Row():
                # FR3.1: Single text input for prompt
                prompt_input = gr.Textbox(
                    label="Enter your question",
                    placeholder="Type your question here...",
                    lines=4,
                    scale=4
                )
            
            with gr.Row():
                # Execution mode checkbox
                run_concurrent_checkbox = gr.Checkbox(
                    label="Run Concurrently",
                    value=False,
                    info="When checked: Run all instances at once (faster but more memory). When unchecked: Run in batches of 2 with memory clearing (slower but safer)."
                )
            
            with gr.Row():
                # FR3.2: "Think" button
                think_btn = gr.Button(
                    "🧠 Think",
                    variant="primary",
                    size="lg"
                )
                clear_btn = gr.Button(
                    "🗑️ Clear Results",
                    variant="secondary",
                    size="lg"
                )
            
            gr.Markdown("---")
            
            # UIR3.1: Four-column comparison view
            with gr.Row():
                gr.Markdown("## 📊 Results - Side-by-Side Comparison")
            
            # FR4.2 & UIR3.1: Six dedicated columns for results
            with gr.Row():
                result_1 = gr.Textbox(
                    label="Instance 1 Response",
                    lines=12,
                    interactive=False
                )
                result_2 = gr.Textbox(
                    label="Instance 2 Response",
                    lines=12,
                    interactive=False
                )
                result_3 = gr.Textbox(
                    label="Instance 3 Response",
                    lines=12,
                    interactive=False
                )
            
            with gr.Row():
                result_4 = gr.Textbox(
                    label="Instance 4 Response",
                    lines=12,
                    interactive=False
                )
                result_5 = gr.Textbox(
                    label="Instance 5 Response",
                    lines=12,
                    interactive=False
                )
                result_6 = gr.Textbox(
                    label="Instance 6 Response",
                    lines=12,
                    interactive=False
                )
            
            # Summary stats
            with gr.Row():
                summary_stats = gr.Textbox(
                    label="Summary Statistics",
                    interactive=False,
                    lines=4
                )
            
            # Event handlers
            
            def load_models():
                """Load models and update all dropdowns"""
                models, status_msg = self.load_available_models()
                return (
                    gr.Dropdown(choices=models),
                    gr.Dropdown(choices=models),
                    gr.Dropdown(choices=models),
                    gr.Dropdown(choices=models),
                    gr.Dropdown(choices=models),
                    gr.Dropdown(choices=models),
                    status_msg
                )
            
            def update_memory_estimate(model1, model2, model3, model4, model5, model6):
                """Update memory estimate based on selected models"""
                # Helper to check if model is valid
                def is_valid(m):
                    return m and not m.startswith("---") and not m.startswith("No models") and not m.startswith("Error")
                
                selections = [m for m in [model1, model2, model3, model4, model5, model6] if is_valid(m)]
                if not selections:
                    available = get_available_memory_gb()
                    return f"💾 Available: {available:.1f} GB | No models selected yet"
                
                total_mem = estimate_total_memory_needed(selections)
                available = get_available_memory_gb()
                return f"💾 Available: {available:.1f} GB | {len(selections)} model(s): ~{total_mem:.1f} GB"

            def clear_results():
                """Clear all result displays"""
                empty = ""
                return (empty, empty, empty, empty, empty, empty, empty)

            # Wire up event handlers
            load_models_btn.click(
                fn=load_models,
                outputs=[
                    model_dropdown_1,
                    model_dropdown_2,
                    model_dropdown_3,
                    model_dropdown_4,
                    model_dropdown_5,
                    model_dropdown_6,
                    load_status
                ]
            )
            
            # Update memory estimate when any dropdown changes
            for dropdown in [model_dropdown_1, model_dropdown_2, model_dropdown_3, model_dropdown_4, model_dropdown_5, model_dropdown_6]:
                dropdown.change(
                    fn=update_memory_estimate,
                    inputs=[model_dropdown_1, model_dropdown_2, model_dropdown_3, model_dropdown_4, model_dropdown_5, model_dropdown_6],
                    outputs=memory_estimate
                )
            
            configure_btn.click(
                fn=self.configure_instances_handler,
                inputs=[
                    model_dropdown_1,
                    model_dropdown_2,
                    model_dropdown_3,
                    model_dropdown_4,
                    model_dropdown_5,
                    model_dropdown_6,
                    system_prompt_1,
                    system_prompt_2,
                    system_prompt_3,
                    system_prompt_4,
                    system_prompt_5,
                    system_prompt_6
                ],
                outputs=[
                    status_1,
                    status_2,
                    status_3,
                    status_4,
                    status_5,
                    status_6,
                    overall_status,
                    memory_estimate
                ]
            )
            
            think_btn.click(
                fn=self.think_handler,
                inputs=[prompt_input, run_concurrent_checkbox],
                outputs=[
                    result_1,
                    result_2,
                    result_3,
                    result_4,
                    result_5,
                    result_6,
                    summary_stats
                ]
            )
            
            clear_btn.click(
                fn=clear_results,
                outputs=[
                    result_1,
                    result_2,
                    result_3,
                    result_4,
                    result_5,
                    result_6,
                    summary_stats
                ]
            )
            
            # Copyright notice
            gr.Markdown(
                """
                ---
                
                <div style="text-align: center; color: #666; font-size: 0.9em; margin-top: 20px;">
                Elder Brain v0.3 | Copyright Buttonwood Associates 2025
                </div>
                """
            )
        
        return interface
    
    def launch(self, **kwargs):
        """Launch the Gradio interface"""
        interface = self.create_interface()
        interface.launch(**kwargs)

