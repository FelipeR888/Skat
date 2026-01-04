import unittest
from src.card import Card
from src.state import GameState
from src.deck import Deck
from src.hand import Hand
from src.enums import GameType

class TestGameState(unittest.TestCase):
    def test_register_deal_and_views(self):
        deck = Deck()
        hands, skat = deck.deal()

        gs = GameState(dealer_index=0, num_players=3)
        gs.register_deal(hands, skat)

        # global in-play should contain 32 cards
        self.assertEqual(len(gs.global_in_play), 32)

        # each player view should have their current_hand set and know their own cards
        for i, hand in enumerate(hands):
            pv = gs.get_player_view(i)
            self.assertIsNotNone(pv.current_hand)
            hand_cards = set(hand.cards)
            # known_cards should include the player's own cards
            self.assertTrue(hand_cards.issubset(set(Deck().cards)-pv.unknown_cards))

    def test_observe_play_updates_global_and_views(self):
        deck = Deck()
        hands, skat = deck.deal()
        gs = GameState(dealer_index=0, num_players=3)
        gs.register_deal(hands, skat)

        # simulate a play: first card from player 0
        card = hands[0].cards[0]
        gs.observe_play(card)

        # global_in_play no longer contains that card
        self.assertNotIn(card, gs.global_in_play)

        # all player views should have observed and removed it from known_in_play
        for i in range(3):
            pv = gs.get_player_view(i)
            self.assertIn(card, set(Deck().cards)-pv.unknown_cards)
            self.assertNotIn(card, pv.unknown_cards)

    def test_register_game_announcement_adds_points_and_skat_known(self):
        deck = Deck()
        hands, skat = deck.deal()
        gs = GameState(dealer_index=0, num_players=3)
        gs.register_deal(hands, skat)

        # choose player 1 as declarer
        winner = 1
        gs.register_winning_bid(winner, 18)

        # define gedrueckte_karten (cards that will be discarded) and resulting hand
        gedrueckte = [hands[winner].cards[-1], hands[winner].cards[-2]]
        # simulate new hand after dropping those two
        new_hand = Hand([c for c in hands[winner].cards if c not in gedrueckte])

        before_score = gs.get_player_view(winner).score
        gs.register_game_announcement(GameType.CLUBS, gedrueckte, new_hand)

        # points added equal to sum of rank point values of gedrueckte cards
        expected_points = sum(Card.RANK_POINT_VALUE[c.rank] for c in gedrueckte)
        self.assertEqual(gs.get_player_view(winner).score, before_score + expected_points)

    def test_determine_winning_card_non_trump_same_suit(self):
        gs = GameState(dealer_index=0, num_players=3)
        # set a game where Hearts are trump so Clubs are non-trump
        gs.game = GameType.HEARTS

        first = Card('Clubs', '10')
        second = Card('Clubs', 'K')
        third = Card('Diamonds', '7')

        winner = gs._determine_winning_card([first, second, third])
        self.assertEqual(winner, first)

    def test_determine_winning_card_non_trump_same_suit2(self):
        gs = GameState(dealer_index=0, num_players=3)
        # set a game where Hearts are trump so Clubs are non-trump
        gs.game = GameType.HEARTS

        first = Card('Clubs', '9')
        second = Card('Clubs', 'K')
        third = Card('Diamonds', '7')

        winner = gs._determine_winning_card([first, second, third])
        self.assertEqual(winner, second)

    def test_determine_winning_card_non_trump_diff_suits(self):
        gs = GameState(dealer_index=0, num_players=3)
        # set a game where Hearts are trump so Clubs are non-trump
        gs.game = GameType.HEARTS

        first = Card('Clubs', '10')
        second = Card('Spades', 'K')
        third = Card('Diamonds', 'A')

        winner = gs._determine_winning_card([first, second, third])
        self.assertEqual(winner, first)

    def test_determine_winning_card_trump_beats_non_trump(self):
        gs = GameState(dealer_index=0, num_players=3)
        gs.game = GameType.HEARTS

        first = Card('Clubs', 'A')
        second = Card('Spades', 'J')  # jack is always trump
        third = Card('Clubs', 'K')

        winner = gs._determine_winning_card([first, second, third])
        self.assertEqual(winner, second)

    def test_determine_winning_card_trump_jack_ordering(self):
        gs = GameState(dealer_index=0, num_players=3)
        gs.game = GameType.SPADES

        # two jacks: ordering decided by suit_index comparison in implementation
        first = Card('Hearts', 'J')
        second = Card('Clubs', 'J')
        third = Card('Diamonds', '7')

        # second jack (Clubs) has lower suit_index than first (Hearts) and should win
        winner = gs._determine_winning_card([first, second, third])
        self.assertEqual(winner, second)

    def test_determine_winning_card_null_jacks(self):
        gs = GameState(dealer_index=0, num_players=3)
        # Null Game so Jacks are not trumps
        gs.game = GameType.NULL

        first = Card('Clubs', '10')
        second = Card('Spades', 'J')
        third = Card('Diamonds', 'J')

        winner = gs._determine_winning_card([first, second, third])
        self.assertEqual(winner, first)

    def test_determine_winning_card_null_10(self):
        gs = GameState(dealer_index=0, num_players=3)
        # Null Game so 10s are lower than Queens / Kings
        gs.game = GameType.NULL

        first = Card('Clubs', '10')
        second = Card('Clubs', 'K')
        third = Card('Diamonds', 'J')

        winner = gs._determine_winning_card([first, second, third])
        self.assertEqual(winner, second)


if __name__ == '__main__':
    unittest.main()
