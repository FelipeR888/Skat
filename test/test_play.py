import unittest
from unittest.mock import patch, MagicMock

from src.game import Game
from src.card import Card


class FakePlayerView:
    def __init__(self, player_index, cards, ist_spieler=False):
        self.player_index = player_index
        self.ist_spieler = ist_spieler
        # simple hand-like object with a mutable cards list
        self.current_hand = type("H", (), {"cards": list(cards)})
        self.played = []

    def get_playable_card_anspielen(self):
        card = self.current_hand.cards.pop(0)
        self.played.append(card)
        return card

    def get_playable_card_zugeben(self, first_card, second_card=None, spieler_was_first=False):
        return self.get_playable_card_anspielen()  # for simplicity, just play the next card

    def play(self, card):
        # remove card from hand when game state notifies
        if card in self.current_hand.cards:
            self.current_hand.cards.remove(card)

    def observe_play(self, card):
        # optional: mirror real behaviour by removing from unknowns; noop for fake
        pass


class FakeGameState:
    def __init__(self, players):
        self.players = players
        self.num_players = len(players)
        self.kommt_raus = players[0]
        self.evaluate_trick_called = None
        self.original_skat = []
        self.winning_bid = 0

    def get_next_player(self, current_player):
        return self.players[(current_player.player_index + 1) % self.num_players]

    def verify_valid_play(self, first_card, played_card, player_index):
        # Accept all plays in this fake
        return None

    def observe_play(self, player_index, card):
        # Simulate notifying the player view and removing the card from their hand
        pv = self.players[player_index]
        pv.play(card)

    def evaluate_trick(self, first_card, second_card, third_card):
        self.evaluate_trick_called = (first_card, second_card, third_card)


class TestPlayRound(unittest.TestCase):
    def test_play_round_evaluates_trick_with_three_nontrivial_cards(self):
        # Prepare three known cards
        c1 = Card("Clubs", "A")
        c2 = Card("Spades", "10")
        c3 = Card("Hearts", "K")

        p0 = FakePlayerView(0, [c1])
        p1 = FakePlayerView(1, [c2])
        p2 = FakePlayerView(2, [c3])

        fake_state = FakeGameState([p0, p1, p2])

        g = Game(dealer=0)
        # replace game's state with our fake implementation
        g.state = fake_state

        # Run one round
        g.play_round()

        # Assert evaluate_trick was called with the cards that were actually played
        self.assertIsNotNone(fake_state.evaluate_trick_called)
        self.assertEqual(fake_state.evaluate_trick_called, (c1, c2, c3))

        # Assert players' hands are empty (cards removed)
        self.assertEqual(p0.current_hand.cards, [])
        self.assertEqual(p1.current_hand.cards, [])
        self.assertEqual(p2.current_hand.cards, [])

class TestPlay(unittest.TestCase):
    def test_play_all_pass_short_circuit(self):
        g = Game(dealer=0)

        # Force reizen to indicate everyone passed
        with patch.object(Game, "reizen", return_value=(-1, 0)):
            result = g.play()
        self.assertEqual(result, (-1, 0))

    def test_play_success_path_short_circuit_rounds(self):
        g = Game(dealer=0)
        # Force a winner and bid
        with patch.object(Game, "reizen", return_value=(0, 18)):
            # Make the player's hand.take_skat... return a made-up game and two discarded cards
            fake_hand = MagicMock()
            fake_hand.take_skat_and_determine_game.return_value = ("Clubs", [])
            with patch.object(Game, "get_player_hand", return_value=fake_hand):
                # replace state with a fake that has the necessary called methods
                fake_state = MagicMock()
                fake_state.dealer = MagicMock(player_index=0)
                fake_state.spieler = MagicMock(player_index=0)
                fake_state.kommt_raus = MagicMock(player_index=0)
                fake_state.register_winning_bid = MagicMock()
                fake_state.register_game_announcement = MagicMock()
                fake_state.evaluate_game_result.return_value = (0, 120)

                g.state = fake_state
                # prevent full play_round logic: patch it to no-op
                with patch.object(Game, "play_round", return_value=None):
                    result = g.play()
        self.assertEqual(result, (0, 120))


if __name__ == "__main__":
    unittest.main()

