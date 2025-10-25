"""
Convenience script to run Elder Brain from project root
"""

import os

# Set Ollama to process models sequentially (not in parallel)
# This prevents memory conflicts when running multiple models
os.environ['OLLAMA_NUM_PARALLEL'] = '1'

from src.main import main

if __name__ == "__main__":
    main()



