import sys
import os

# Ensure src and test are in the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'test'))

from test import deal_tests, deck_test_cases

if __name__ == "__main__":
    deal_tests.test_deal_completeness()
    deal_tests.test_hand()

    deck_test_cases.test_complete_deck_cases()




