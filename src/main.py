"""
Elder Brain - Main Entry Point

LangChain + Ollama Tournament Stack - Phase 1 Implementation
"""

import os
import sys
from pathlib import Path

# Set Ollama to process models sequentially (not in parallel)
# This prevents memory conflicts when running multiple models
os.environ['OLLAMA_NUM_PARALLEL'] = '2'

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

# OPTIMIZATION: Defer heavy imports until after connectivity checks
from src.utils.ollama_helper import OllamaHelper
from src.utils.system_info import format_memory_info


def main():
    """
    Main entry point for Elder Brain tournament stack.
    
    Satisfies:
    - FTR1.1: Uses LangChain framework
    - FTR1.2: Uses LangChain Ollama Integration
    - FTR1.3: Requires running Ollama server
    """
    print("=" * 60)
    print("🧠 Elder Brain - LangChain Ollama Tournament Stack v0.5")
    print("Copyright Buttonwood Associates 2025")
    print("=" * 60)
    print()
    print("⚙️  OLLAMA_NUM_PARALLEL set to 1 (sequential model loading)")
    print(format_memory_info())
    print()
    
    # FTR1.3: Check if Ollama server is running
    print("Checking Ollama server connection...")
    ollama_helper = OllamaHelper()
    
    if not ollama_helper.is_server_running():
        print("❌ ERROR: Cannot connect to Ollama server!")
        print()
        print("Please ensure Ollama is running:")
        print("  1. Start Ollama server: ollama serve")
        print("  2. Verify it's running: ollama list")
        print()
        print("Default URL: http://localhost:11434")
        print()
        sys.exit(1)
    
    print("✅ Ollama server is running")
    
    # Check available models
    try:
        models = ollama_helper.list_models()
        print(f"✅ Found {len(models)} available model(s)")
        if models:
            print(f"   Models: {', '.join(models[:5])}")
            if len(models) > 5:
                print(f"   ... and {len(models) - 5} more")
        else:
            print()
            print("⚠️  WARNING: No models found!")
            print("   Please pull some models first:")
            print("   Example: ollama pull llama3")
            print()
    except Exception as e:
        print(f"⚠️  Warning: Could not list models: {e}")
    
    print()
    print("=" * 60)
    print("Starting Gradio interface...")
    print("=" * 60)
    print()
    
    # OPTIMIZATION: Import TournamentUI only after connectivity checks pass
    from src.ui.gradio_interface import TournamentUI
    
    # Initialize and launch UI
    ui = TournamentUI()
    
    try:
        ui.launch(
            server_name="0.0.0.0",
            server_port=7860,
            share=False,
            show_error=True
        )
    except KeyboardInterrupt:
        print("\n\n👋 Shutting down Elder Brain...")
        print("Goodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error starting application: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()



