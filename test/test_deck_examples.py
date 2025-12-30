import unittest
from src.card import Card
from src.hand import Hand
from src.deck import Deck


class TestDeckExamples(unittest.TestCase):
    def setUp(self):
        # valid distribution
        self.valid_hand_1 = Hand([
            Card('Clubs', '7'), Card('Clubs', '8'), Card('Clubs', '9'), Card('Clubs', '10'),
            Card('Clubs', 'J'), Card('Clubs', 'Q'), Card('Clubs', 'K'), Card('Clubs', 'A'),
            Card('Spades', '7'), Card('Spades', '8')
        ])
        self.valid_hand_2 = Hand([
            Card('Spades', '9'), Card('Spades', '10'), Card('Spades', 'J'), Card('Spades', 'Q'),
            Card('Spades', 'K'), Card('Spades', 'A'), Card('Hearts', '7'), Card('Hearts', '8'),
            Card('Hearts', '9'), Card('Hearts', '10')
        ])
        self.valid_hand_3 = Hand([
            Card('Hearts', 'J'), Card('Hearts', 'Q'), Card('Hearts', 'K'), Card('Hearts', 'A'),
            Card('Diamonds', '7'), Card('Diamonds', '8'), Card('Diamonds', '9'), Card('Diamonds', '10'),
            Card('Diamonds', 'J'), Card('Diamonds', 'Q')
        ])
        self.valid_skat = [Card('Diamonds', 'K'), Card('Diamonds', 'A')]

        # invalid examples
        self.invalid_hand_1 = Hand([
            Card('Hearts', 'J'), Card('Hearts', 'Q'), Card('Hearts', 'K'), Card('Hearts', 'A'),
            Card('Diamonds', '7'), Card('Diamonds', '8'), Card('Diamonds', '9'), Card('Diamonds', '10'),
            Card('Diamonds', 'J')
        ])  # Only 9 cards
        self.invalid_skat_1 = [Card('Diamonds', 'J'), Card('Diamonds', 'A')]

    def test_valid_deck_passes(self):
        deck = Deck()
        # should not raise
        deck.test_complete_deck([self.valid_hand_1, self.valid_hand_2, self.valid_hand_3], self.valid_skat)

    def test_invalid_hand_raises(self):
        deck = Deck()
        with self.assertRaises(AssertionError):
            deck.test_complete_deck([self.valid_hand_1, self.valid_hand_2, self.invalid_hand_1], self.valid_skat)

    def test_invalid_skat_raises(self):
        deck = Deck()
        with self.assertRaises(AssertionError):
            deck.test_complete_deck([self.valid_hand_1, self.valid_hand_2, self.valid_hand_3], self.invalid_skat_1)


if __name__ == "__main__":
    unittest.main()


