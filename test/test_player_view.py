import unittest

from src.player_view import PlayerView
from src.card import Card
from src.hand import Hand
from src.deck import Deck
from src.enums import GameType


class TestPlayerView(unittest.TestCase):
    def setUp(self):
        all_cards = set(Deck().cards)
        self.pv = PlayerView(0, all_cards)

    def test_get_playable_card_null_muss_zugeben_plays_lowest_of_longest_suit(self):
        # Clubs: 7, K (2 cards) is the longest suit -> should play 7 of Clubs
        hand_cards = [
            Card("Clubs", "7"),
            Card("Clubs", "K"),
            Card("Hearts", "A"),
            Card("Diamonds", "10"),
        ]
        self.pv.set_hand(Hand(hand_cards))
        self.pv.set_game_type(GameType.NULL)

        played = self.pv.get_playable_card_null(
            self.pv.current_hand.cards, match_color_forced=True
        )
        self.assertEqual(played, Card("Clubs", "7"))

    def test_get_playable_card_null_free_play_plays_highest_of_shortest_suit(self):
        # Clubs: K (1 card) is the shortest suit -> should play highest (K of Clubs)
        hand_cards = [
            Card("Clubs", "K"),
            Card("Hearts", "A"),
            Card("Hearts", "Q"),
            Card("Diamonds", "10"),
            Card("Diamonds", "7"),
        ]
        self.pv.set_hand(Hand(hand_cards))
        self.pv.set_game_type(GameType.NULL)

        played = self.pv.get_playable_card_null(
            self.pv.current_hand.cards, match_color_forced=False
        )
        self.assertEqual(played, Card("Clubs", "K"))

    def test_get_playable_card_zugeben_when_following_uses_null_rule(self):
        # First card is Clubs; player has Clubs K and Clubs 7 -> must follow -> lowest of longest suit (Clubs -> 7)
        hand_cards = [Card("Clubs", "7"), Card("Clubs", "K"), Card("Hearts", "A")]
        self.pv.set_hand(Hand(hand_cards))
        self.pv.set_game_type(GameType.NULL)

        first = Card("Clubs", "9")
        played = self.pv.get_playable_card_zugeben(first_card=first)
        self.assertEqual(played, Card("Clubs", "7"))

    def test_get_playable_card_anspielen_null_delegates_to_null_heuristic(self):
        hand_cards = [Card("Clubs", "7"), Card("Clubs", "K"), Card("Hearts", "A")]
        self.pv.set_hand(Hand(hand_cards))
        self.pv.set_game_type(GameType.NULL)

        expected = self.pv.get_playable_card_null(self.pv.current_hand.cards)
        got = self.pv.get_playable_card_anspielen()
        self.assertEqual(got, expected)

    def test_spieler_plays_jack_of_clubs_when_trumps_outside(self):
        # Spieler should try to draw trumps: if they have J of Clubs and other trumps remain unknown,
        # they should play the J of Clubs when leading.
        hand_cards = [Card("Clubs", "J"), Card("Hearts", "A"), Card("Diamonds", "7")]
        self.pv.set_hand(Hand(hand_cards))
        self.pv.set_game_type(GameType.CLUBS)
        self.pv.unknown_cards = {Card("Spades", "J")}
        # mark this view as the Spieler
        self.pv.ist_spieler = True

        played = self.pv.get_playable_card_anspielen()
        self.assertEqual(played, Card("Clubs", "J"))

    def test_stechen_returns_winning_card_when_possible(self):
        # Setup a scenario where one of the playable cards can win the trick
        hand_cards = [Card("Clubs", "A"), Card("Clubs", "10"), Card("Hearts", "K")]
        self.pv.set_hand(Hand(hand_cards))
        self.pv.set_game_type(GameType.HEARTS)

        # current trick has a lower Clubs card
        cards_in_trick = [Card("Clubs", "9")]
        playable = [Card("Clubs", "10"), Card("Clubs", "A")]

        chosen = self.pv._stechen(playable, cards_in_trick)
        # chosen card should be one that actually wins the trick
        self.assertIn(chosen, playable)
        self.assertEqual(chosen, Card("Clubs", "10"))

    def test_stechen_returns_least_valuable_when_no_winner(self):
        # No playable card can win the trick: expect least-valuable (avoid points) returned
        hand_cards = [Card("Hearts", "7"), Card("Hearts", "8"), Card("Diamonds", "7")]
        self.pv.set_hand(Hand(hand_cards))
        self.pv.set_game_type(GameType.SPADES)

        cards_in_trick = [Card("Clubs", "A")]
        playable = [Card("Hearts", "7"), Card("Hearts", "8")]

        chosen = self.pv._stechen(playable, cards_in_trick)
        # should be one of playable and the least-valuable according to Hand quantifier
        self.assertIn(chosen, playable)
        expected = min(
            playable,
            key=lambda card: Hand(self.pv.original_hand).quantify_usefulness_of_card(
                card, self.pv.game_type, avoid_points=True
            ),
        )
        self.assertEqual(chosen, expected)


if __name__ == "__main__":
    unittest.main()
