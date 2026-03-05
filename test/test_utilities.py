import unittest
from src.card import Card
from src.enums import GameType
from src.state import GameState
from src.utilities import (
    determine_winning_card,
    get_valid_suit_cards,
    determine_multiplier,
)


class TestUtilities(unittest.TestCase):
    def test_filters_by_suit_excluding_jack(self):
        cards = [Card("Clubs", "A"), Card("Clubs", "J"), Card("Hearts", "10")]
        result = get_valid_suit_cards(cards, suit="Clubs", is_trump=False)
        self.assertIn(Card("Clubs", "A"), result)
        self.assertNotIn(Card("Clubs", "J"), result)

    def test_includes_jacks_when_is_trump(self):
        cards = [Card("Clubs", "A"), Card("Spades", "J"), Card("Clubs", "J")]
        result = get_valid_suit_cards(cards, suit="Clubs", is_trump=True)
        # Ace of clubs plus both jacks (one from suit aggregation, one from trump aggregation)
        self.assertIn(Card("Clubs", "A"), result)
        self.assertIn(Card("Spades", "J"), result)
        self.assertIn(Card("Clubs", "J"), result)
        self.assertEqual(len(result), 3)

    def test_null_game_allows_jacks_in_suit(self):
        cards = [Card("Clubs", "J"), Card("Clubs", "A")]
        result = get_valid_suit_cards(
            cards, suit="Clubs", is_trump=False, game=GameType.NULL
        )
        self.assertIn(Card("Clubs", "J"), result)
        self.assertIn(Card("Clubs", "A"), result)
        self.assertEqual(len(result), 2)

    def test_null_game_with_is_trump_may_produce_duplicates(self):
        # current implementation appends suit-matching jacks and then appends all jacks again
        cards = [Card("Clubs", "J"), Card("Spades", "J"), Card("Clubs", "A")]
        result = get_valid_suit_cards(
            cards, suit="Clubs", is_trump=True, game=GameType.NULL
        )
        # Expect the Clubs J to appear twice under current implementation
        clubs_j_count = sum(1 for c in result if c == Card("Clubs", "J"))
        self.assertGreaterEqual(clubs_j_count, 1)
        self.assertEqual(len(result), 4)

    def test_determine_multiplier_empty_and_various(self):
        # no jacks present -> ohne = 4 -> max = 4 -> result = 5
        self.assertEqual(determine_multiplier([]), 5)

        # only Clubs J -> mit = 1 -> result = 2
        self.assertEqual(determine_multiplier([Card("Clubs", "J")]), 2)

        # only Spades J -> mit = 0, ohne = 1 -> result = 2
        self.assertEqual(determine_multiplier([Card("Spades", "J")]), 2)

        # Clubs + Spades -> mit = 2 -> result = 3
        self.assertEqual(
            determine_multiplier([Card("Clubs", "J"), Card("Spades", "J")]), 3
        )

        # all four jacks -> mit = 4 -> result = 5
        self.assertEqual(
            determine_multiplier(
                [
                    Card("Clubs", "J"),
                    Card("Spades", "J"),
                    Card("Hearts", "J"),
                    Card("Diamonds", "J"),
                ]
            ),
            5,
        )

    def test_determine_winning_card_non_trump_same_suit(self):
        gs = GameState(dealer_index=0, num_players=3)
        # set a game where Hearts are trump so Clubs are non-trump
        gs.game = GameType.HEARTS

        first = Card("Clubs", "10")
        second = Card("Clubs", "K")
        third = Card("Diamonds", "7")

        winner = determine_winning_card(gs.game, [first, second, third])
        self.assertEqual(winner, first)

    def test_determine_winning_card_non_trump_same_suit2(self):
        gs = GameState(dealer_index=0, num_players=3)
        # set a game where Hearts are trump so Clubs are non-trump
        gs.game = GameType.HEARTS

        first = Card("Clubs", "9")
        second = Card("Clubs", "K")
        third = Card("Diamonds", "7")

        winner = determine_winning_card(gs.game, [first, second, third])
        self.assertEqual(winner, second)

    def test_determine_winning_card_non_trump_diff_suits(self):
        gs = GameState(dealer_index=0, num_players=3)
        # set a game where Hearts are trump so Clubs are non-trump
        gs.game = GameType.HEARTS

        first = Card("Clubs", "10")
        second = Card("Spades", "K")
        third = Card("Diamonds", "A")

        winner = determine_winning_card(gs.game, [first, second, third])
        self.assertEqual(winner, first)

    def test_determine_winning_card_trump_beats_non_trump(self):
        gs = GameState(dealer_index=0, num_players=3)
        gs.game = GameType.HEARTS

        first = Card("Clubs", "A")
        second = Card("Spades", "J")  # jack is always trump
        third = Card("Clubs", "K")

        winner = determine_winning_card(gs.game, [first, second, third])
        self.assertEqual(winner, second)

    def test_determine_winning_card_trump_jack_ordering(self):
        gs = GameState(dealer_index=0, num_players=3)
        gs.game = GameType.SPADES

        # two jacks: ordering decided by suit_index comparison in implementation
        first = Card("Hearts", "J")
        second = Card("Clubs", "J")
        third = Card("Diamonds", "7")

        # second jack (Clubs) has lower suit_index than first (Hearts) and should win
        winner = determine_winning_card(gs.game, [first, second, third])
        self.assertEqual(winner, second)

    def test_determine_winning_card_null_jacks(self):
        gs = GameState(dealer_index=0, num_players=3)
        # Null Game so Jacks are not trumps
        gs.game = GameType.NULL

        first = Card("Clubs", "10")
        second = Card("Spades", "J")
        third = Card("Diamonds", "J")

        winner = determine_winning_card(gs.game, [first, second, third])
        self.assertEqual(winner, first)

    def test_determine_winning_card_null_10(self):
        gs = GameState(dealer_index=0, num_players=3)
        # Null Game so 10s are lower than Queens / Kings
        gs.game = GameType.NULL

        first = Card("Clubs", "10")
        second = Card("Clubs", "K")
        third = Card("Diamonds", "J")

        winner = determine_winning_card(gs.game, [first, second, third])
        self.assertEqual(winner, second)

    def test_determine_winning_card_jack_wins_vs_clubs(self):
        gs = GameState(dealer_index=0, num_players=3)
        # Null Game so 10s are lower than Queens / Kings
        gs.game = GameType.CLUBS

        first = Card("Clubs", "10")
        second = Card("Clubs", "K")
        third = Card("Diamonds", "J")

        winner = determine_winning_card(gs.game, [first, second, third])
        self.assertEqual(winner, third)

    def test_determine_winning_card_number_wins(self):
        gs = GameState(dealer_index=0, num_players=3)
        # Null Game so 10s are lower than Queens / Kings
        gs.game = GameType.SPADES

        first = Card("Spades", "8")
        second = Card("Spades", "7")
        third = Card("Spades", "9")

        winner = determine_winning_card(gs.game, [first, second, third])
        self.assertEqual(winner, third)


if __name__ == "__main__":
    unittest.main()
