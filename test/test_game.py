import unittest
from unittest.mock import patch

from src.game import Game
from src.hand import Hand
from src.enums import REIZEN_VALUES


class MockHand:
    def __init__(self, bid: int):
        self._bid = bid

    def determine_reizwert(self):
        # Return a dummy game type and the provided bid value
        return None, self._bid


class TestGame(unittest.TestCase):
    def test_reizen_all_pass(self):
        """When all players report a reizwert of 0, reizen should return (-1, 0)."""
        game = Game(dealer=0)

        with patch("src.game.Game.get_player_hand", new=lambda self, i: MockHand(0)):
            winner, reizwert = game.reizen(0)

        self.assertEqual(winner, -1)
        self.assertEqual(reizwert, 0)

    def test_reizen_highest_bidder_wins(self):
        """The player with the highest available bid should become the winner.

        We assert the returned winner equals the index of the maximum bid and that
        the returned reizwert is a valid value from REIZEN_VALUES and not greater than
        the highest available bid.
        """
        bids = [100, 0, 0]
        game = Game(dealer=0)

        def _get_player_hand(self, i):
            return MockHand(bids[i])

        with patch("src.game.Game.get_player_hand", new=_get_player_hand):
            winner, reizwert = game.reizen(0)

        self.assertEqual(winner, int(bids.index(max(bids))))
        self.assertIn(reizwert, REIZEN_VALUES)
        self.assertLessEqual(reizwert, max(bids))

    def test__reizen_one_value_logic(self):
        """Direct tests of the _reizen_one_value helper with different bid configurations."""
        game = Game(dealer=0)

        # bidder can bid, listener cannot -> bidder should win the exchange
        game.bids = [100, 0, 0]
        self.assertEqual(game._reizen_one_value(0, 1, 18), 0)

        # bidder cannot bid, listener is the only one able to bid -> listener is returned
        game.bids = [0, 100, 0]
        self.assertEqual(game._reizen_one_value(0, 1, 50), 1)

    def test_get_player_hand_returns_hand(self):
        """get_player_hand should return a Hand with 10 cards after initialization."""
        game = Game(dealer=0)
        hand = game.get_player_hand(0)
        self.assertIsInstance(hand, Hand)
        self.assertEqual(len(hand.cards), 10)


if __name__ == "__main__":
    unittest.main()
