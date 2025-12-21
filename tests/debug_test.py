import unittest
import sys
import os

print("Starting debug test...")

# Add root to path explicitly just in case
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

try:
    print("Attempting import...")
    from src.core.tournament_manager import TournamentManager
    print("Import successful")
    IMPORT_SUCCESS = True
except Exception as e:
    print(f"Import failed: {e}")
    IMPORT_SUCCESS = False
    IMPORT_ERROR = str(e)

class TestDebug(unittest.TestCase):
    def test_import(self):
        if not IMPORT_SUCCESS:
            self.fail(f"Import failed: {IMPORT_ERROR}")
        self.assertTrue(True)

if __name__ == '__main__':
    print("Running unittest.main()...")
    unittest.main()
