import unittest
from src.card import Card
from src.enums import GameType
from src.utilities import get_valid_suit_cards, determine_multiplier


class TestUtilities(unittest.TestCase):
    def test_filters_by_suit_excluding_jack(self):
        cards = [Card('Clubs', 'A'), Card('Clubs', 'J'), Card('Hearts', '10')]
        result = get_valid_suit_cards(cards, suit='Clubs', is_trump=False)
        self.assertIn(Card('Clubs', 'A'), result)
        self.assertNotIn(Card('Clubs', 'J'), result)

    def test_includes_jacks_when_is_trump(self):
        cards = [Card('Clubs', 'A'), Card('Spades', 'J'), Card('Clubs', 'J')]
        result = get_valid_suit_cards(cards, suit='Clubs', is_trump=True)
        # Ace of clubs plus both jacks (one from suit aggregation, one from trump aggregation)
        self.assertIn(Card('Clubs', 'A'), result)
        self.assertIn(Card('Spades', 'J'), result)
        self.assertIn(Card('Clubs', 'J'), result)
        self.assertEqual(len(result), 3)

    def test_null_game_allows_jacks_in_suit(self):
        cards = [Card('Clubs', 'J'), Card('Clubs', 'A')]
        result = get_valid_suit_cards(cards, suit='Clubs', is_trump=False, game=GameType.NULL)
        self.assertIn(Card('Clubs', 'J'), result)
        self.assertIn(Card('Clubs', 'A'), result)
        self.assertEqual(len(result), 2)

    def test_null_game_with_is_trump_may_produce_duplicates(self):
        # current implementation appends suit-matching jacks and then appends all jacks again
        cards = [Card('Clubs', 'J'), Card('Spades', 'J'), Card('Clubs', 'A')]
        result = get_valid_suit_cards(cards, suit='Clubs', is_trump=True, game=GameType.NULL)
        # Expect the Clubs J to appear twice under current implementation
        clubs_j_count = sum(1 for c in result if c == Card('Clubs', 'J'))
        self.assertGreaterEqual(clubs_j_count, 1)
        self.assertEqual(len(result), 4)

    def test_determine_multiplier_empty_and_various(self):
        # no jacks present -> ohne = 4 -> max = 4 -> result = 5
        self.assertEqual(determine_multiplier([]), 5)

        # only Clubs J -> mit = 1 -> result = 2
        self.assertEqual(determine_multiplier([Card('Clubs', 'J')]), 2)

        # only Spades J -> mit = 0, ohne = 1 -> result = 2
        self.assertEqual(determine_multiplier([Card('Spades', 'J')]), 2)

        # Clubs + Spades -> mit = 2 -> result = 3
        self.assertEqual(determine_multiplier([Card('Clubs', 'J'), Card('Spades', 'J')]), 3)

        # all four jacks -> mit = 4 -> result = 5
        self.assertEqual(
            determine_multiplier([
                Card('Clubs', 'J'), Card('Spades', 'J'), Card('Hearts', 'J'), Card('Diamonds', 'J')
            ]),
            5,
        )



if __name__ == '__main__':
    unittest.main()
