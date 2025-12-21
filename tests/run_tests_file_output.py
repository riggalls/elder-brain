import unittest
import sys
import os
from unittest.mock import MagicMock

# Redirect stderr to a file
sys.stderr = open('test_output.txt', 'w')

# Add project root to path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, project_root)

# Mock langchain_ollama if not installed
try:
    import langchain_ollama
except ImportError:
    print("Warning: langchain_ollama not found. Mocking it for tests.")
    sys.modules['langchain_ollama'] = MagicMock()
    sys.modules['langchain_ollama.ChatOllama'] = MagicMock()

# Import tests
from tests.test_system_info import TestSystemInfo
from tests.test_model_info import TestModelInfo
from tests.test_ollama_helper import TestOllamaHelper
from tests.test_tournament_manager import TestTournamentManager

if __name__ == '__main__':
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    suite.addTests(loader.loadTestsFromTestCase(TestSystemInfo))
    suite.addTests(loader.loadTestsFromTestCase(TestModelInfo))
    suite.addTests(loader.loadTestsFromTestCase(TestOllamaHelper))
    suite.addTests(loader.loadTestsFromTestCase(TestTournamentManager))
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    sys.stderr.close()
    if not result.wasSuccessful():
        sys.exit(1)

