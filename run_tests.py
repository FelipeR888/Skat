import sys
import os

# Ensure src and test are in the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'test'))

from test import test_deal, test_deck_examples, test_reizen_examples

if __name__ == "__main__":
    test_deal.test_deal_completeness()
    test_deal.test_hand()

    test_deck_examples.test_complete_deck_cases()

    test_reizen_examples.test_reizen_expected_values()

