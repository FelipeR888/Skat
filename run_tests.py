import sys
import os
import unittest

import logging

logging.basicConfig(level=logging.DEBUG, format="%(levelname)s:%(name)s:%(message)s")

# Ensure project root is in the path so `import src...` works
ROOT = os.path.dirname(__file__)
# Add project root (not the src folder) so package `src` can be imported
sys.path.insert(0, ROOT)


def run():
    # Discover and run unittest tests in the test directory
    loader = unittest.TestLoader()
    # Use the test package directory
    start_dir = os.path.join(ROOT, "test")
    suite = loader.discover(start_dir=start_dir, pattern="test_*.py")
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(run())
