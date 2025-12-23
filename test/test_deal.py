import unittest
from src.deck import Deck


class TestDeal(unittest.TestCase):
    def test_deal_completeness(self):
        deck = Deck()
        deck.shuffle()
        hands, skat = deck.deal()
        deck.test_complete_deck(hands, skat)

    def test_hand_shown(self):
        deck = Deck()
        deck.shuffle()
        hands, _ = deck.deal()
        # show the first player's hand (keeps original behavior)
        print("First player's hand:")
        hands[0].show()


if __name__ == "__main__":
    unittest.main()
