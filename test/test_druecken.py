import unittest
from src.hand import Hand
from src.card import Card
from src.enums import GameType


class TestDruecken(unittest.TestCase):
    def test_druecken_grand_removes_tens_and_k(self):
        # Hand from test_reizen_examples Hand 1 (Grand)
        hand = Hand(
            [
                Card("Clubs", "J"),
                Card("Spades", "J"),
                Card("Hearts", "J"),
                Card("Diamonds", "A"),
                Card("Diamonds", "K"),
                Card("Diamonds", "Q"),
                Card("Clubs", "A"),
                Card("Spades", "A"),
                Card("Hearts", "A"),
                Card("Clubs", "10"),
            ]
        )

        game, _ = hand.determine_reizwert()
        self.assertEqual(game, GameType.GRAND)

        dropped = hand._druecken(game)
        dropped_keys = {(c.suit, c.rank) for c in dropped}

        # Expect to drop the Clubs 10 (single ten) and the next worst (Diamonds K)
        expected = {("Clubs", "10"), ("Diamonds", "K")}
        self.assertEqual(dropped_keys, expected)

    def test_druecken_clubs_drops_heart_ten_and_eight(self):
        # Hand from test_reizen_examples Hand 3 (Clubs)
        hand = Hand(
            [
                Card("Hearts", "J"),
                Card("Diamonds", "J"),
                Card("Clubs", "A"),
                Card("Clubs", "10"),
                Card("Clubs", "K"),
                Card("Spades", "A"),
                Card("Spades", "10"),
                Card("Spades", "K"),
                Card("Hearts", "10"),
                Card("Hearts", "8"),
            ]
        )

        game, _ = hand.determine_reizwert()
        self.assertEqual(game, GameType.CLUBS)

        dropped = hand._druecken(game)
        dropped_keys = {(c.suit, c.rank) for c in dropped}

        expected = {("Hearts", "10"), ("Hearts", "8")}
        self.assertEqual(dropped_keys, expected)


if __name__ == "__main__":
    unittest.main()
