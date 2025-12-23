import sys
import os
import unittest

# Ensure src and test are in the path
ROOT = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(ROOT, 'src'))
sys.path.insert(0, os.path.join(ROOT, 'test'))

def run():
    # Discover and run unittest tests in the test directory
    loader = unittest.TestLoader()
    # Use the test package directory
    start_dir = os.path.join(ROOT, 'test')
    suite = loader.discover(start_dir=start_dir, pattern='test_*.py')
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(run())

