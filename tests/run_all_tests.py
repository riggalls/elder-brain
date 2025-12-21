import unittest
import sys
import os
from unittest.mock import MagicMock

# Add project root to path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, project_root)

# Mock langchain_ollama if not installed (for testing environment)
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
from tests.test_gradio_interface import TestTournamentUI

if __name__ == '__main__':
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test cases
    suite.addTests(loader.loadTestsFromTestCase(TestSystemInfo))
    suite.addTests(loader.loadTestsFromTestCase(TestModelInfo))
    suite.addTests(loader.loadTestsFromTestCase(TestOllamaHelper))
    suite.addTests(loader.loadTestsFromTestCase(TestTournamentManager))
    suite.addTests(loader.loadTestsFromTestCase(TestTournamentUI))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    print(f"Tests run: {result.testsRun}")
    print(f"Successes: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print("="*70)
    
    if not result.wasSuccessful():
        sys.exit(1)

