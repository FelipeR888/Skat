import unittest
from src.enums import GameType
from src.hand import Hand
from src.card import Card


class TestReizenExamples(unittest.TestCase):
    def setUp(self):
        # Hand 1: Grand mit 3. -> 96
        self.hand1 = Hand(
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
        self.hand1_expected_game = GameType.GRAND
        self.hand1_expected_value = 96

        # Hand 2: fairly strong Hearts game -> 30
        self.hand2 = Hand(
            [
                Card("Hearts", "A"),
                Card("Hearts", "K"),
                Card("Hearts", "Q"),
                Card("Hearts", "J"),
                Card("Hearts", "10"),
                Card("Hearts", "9"),
                Card("Hearts", "8"),
                Card("Clubs", "A"),
                Card("Clubs", "7"),
                Card("Spades", "7"),
            ]
        )
        self.hand2_expected_game = GameType.HEARTS
        self.hand2_expected_value = 30

        # Hand 3: good hand, Clubs likely best -> 36
        self.hand3 = Hand(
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
        self.hand3_expected_game = GameType.CLUBS
        self.hand3_expected_value = 36

        # Hand 4: likely Null -> 23
        self.hand4 = Hand(
            [
                Card("Clubs", "7"),
                Card("Clubs", "8"),
                Card("Spades", "7"),
                Card("Spades", "8"),
                Card("Hearts", "7"),
                Card("Hearts", "8"),
                Card("Diamonds", "7"),
                Card("Diamonds", "8"),
                Card("Clubs", "9"),
                Card("Spades", "9"),
            ]
        )
        self.hand4_expected_game = GameType.NULL
        self.hand4_expected_value = 23

        # Hand 5: weak hand -> 0
        self.hand5 = Hand(
            [
                Card("Clubs", "7"),
                Card("Clubs", "8"),
                Card("Clubs", "10"),
                Card("Spades", "9"),
                Card("Spades", "10"),
                Card("Hearts", "Q"),
                Card("Hearts", "K"),
                Card("Hearts", "J"),
                Card("Diamonds", "7"),
                Card("Diamonds", "10"),
            ]
        )
        self.hand5_expected_game = GameType.PASS
        self.hand5_expected_value = 0

    def test_reizen_expected_values(self):
        self.assertEqual(
            self.hand1.determine_reizwert(),
            (self.hand1_expected_game, self.hand1_expected_value),
        )
        self.assertEqual(
            self.hand2.determine_reizwert(),
            (self.hand2_expected_game, self.hand2_expected_value),
        )
        self.assertEqual(
            self.hand3.determine_reizwert(),
            (self.hand3_expected_game, self.hand3_expected_value),
        )
        self.assertEqual(
            self.hand4.determine_reizwert(),
            (self.hand4_expected_game, self.hand4_expected_value),
        )
        self.assertEqual(
            self.hand5.determine_reizwert(),
            (self.hand5_expected_game, self.hand5_expected_value),
        )


if __name__ == "__main__":
    unittest.main()
