from .hand import Hand
from .deck import Deck
import logging
from .state import GameState


class Game:
    def __init__(self, dealer: int = 0):
        self.deck = Deck()

        self.deck.shuffle()
        self.state = GameState(dealer_index=dealer)
        hands, skat = self.deck.deal()
        logging.info(f"Player {dealer + 1} has dealt.")
        self.state.register_deal(hands, skat)

    def reizen(self, dealer: int) -> tuple[int, int]:
        """Perform the Reizen (bidding) phase.

        Starting with player (dealer + 2) bidding against player (dealer + 1),
        iterate through standard reizen values. When a listener's max reizwert is
        exceeded, they pass and roles swap. Continue until one player passes.

        Returns:
            (declarer_index, winning_bid): tuple of the winning player index and bid value.
        """
        REIZEN_VALUES = [
            18,
            20,
            22,
            23,
            24,
            27,
            30,
            33,
            35,
            36,
            40,
            44,
            46,
            48,
            50,
            55,
            59,
            60,
            72,
            96,
            120,
            144,
            168,
            192,
            216,
            240,
        ]

        _, bid_player_1 = self.get_player_hand(0).determine_reizwert()
        _, bid_player_2 = self.get_player_hand(1).determine_reizwert()
        _, bid_player_3 = self.get_player_hand(2).determine_reizwert()
        self.bids = [bid_player_1, bid_player_2, bid_player_3]

        if self.bids == [0, 0, 0]:
            logging.info("[Reizen] All players passed. No declarer.")
            return -1, 0

        bidder = (dealer + 2) % 3
        listener = (dealer + 1) % 3

        first_player_passed = False
        for value in REIZEN_VALUES:
            reizwert = value
            winner = self._reizen_one_value(bidder, listener, reizwert)
            if winner == reizwert:
                continue
            elif not first_player_passed:
                first_player_passed = True
                if winner == bidder:
                    listener = dealer
                else:
                    bidder = dealer

                winner = self._reizen_one_value(bidder, listener, reizwert)
                if winner == reizwert:
                    continue
                else:
                    break
            else:
                break

        logging.info(
            f"[Reizen] Player {winner + 1} wins the bid with value {reizwert}."
        )
        return winner, reizwert

    def _reizen_one_value(self, bidder, listener, value):
        # Simulate one reizen value between bidder and listener
        # Return the winner (bidder or listener) or the value if bid accepted
        if value > self.bids[bidder]:
            logging.info(
                f"[Reizen] Player {bidder + 1} does not want to bid further and passes."
            )
            return listener
        else:
            logging.info(
                f"[Reizen] Player {bidder + 1} bids {value} to Player {listener + 1}"
            )
            if value <= self.bids[listener]:
                logging.info(f"[Reizen] Player {listener + 1} accepts the bid.")
                return value
            else:
                logging.info(f"[Reizen] Player {listener + 1} passes.")
                return bidder

    def play(self):
        winner, reizwert = self.reizen(self.state.dealer.player_index)
        if winner == -1:
            logging.info("All players passed. No declarer.")
            return -1, 0

        self.state.register_winning_bid(winner, reizwert)

        declarer_hand = self.get_player_hand(self.state.spieler.player_index)
        logging.info(
            f"Player {self.state.spieler.player_index + 1} will add the Skat into their Hand choose what game is played."
        )
        game, gedrueckte_karten = declarer_hand.take_skat_and_determine_game(
            self.state.original_skat, self.state.winning_bid
        )
        self.state.register_game_announcement(game, gedrueckte_karten, declarer_hand)

        for i in range(10):
            logging.info(f"--- Starting Round {i + 1} ---")
            logging.info(f"Player {self.state.kommt_raus.player_index + 1} will start.")
            self.play_round()

        return self.state.evaluate_game_result()

    def play_round(self):
        view_first_player = self.state.kommt_raus
        view_second_player = self.state.get_next_player(view_first_player)
        view_third_player = self.state.get_next_player(view_second_player)

        logging.debug(f"- player {view_first_player.player_index + 1}'s turn. -")
        first_card = view_first_player.get_playable_card_anspielen()
        logging.info(f"Player {view_first_player.player_index + 1} plays {first_card}")
        logging.debug(
            f"Cards in Player {view_first_player.player_index + 1}'s hand were {view_first_player.current_hand}"
        )
        self.state.observe_play(view_first_player.player_index, first_card)

        logging.debug(f"- player {view_second_player.player_index + 1}'s turn. -")
        second_card = view_second_player.get_playable_card_zugeben(
            first_card, spieler_was_first=view_first_player.ist_spieler
        )
        logging.info(
            f"Player {view_second_player.player_index + 1} plays {second_card}"
        )
        logging.debug(
            f"Cards in Player {view_second_player.player_index + 1}'s hand were {view_second_player.current_hand}"
        )
        self.state.verify_valid_play(
            first_card, second_card, view_second_player.player_index
        )
        self.state.observe_play(view_second_player.player_index, second_card)

        logging.debug(f"- player {view_third_player.player_index + 1}'s turn. -")
        third_card = view_third_player.get_playable_card_zugeben(
            first_card,
            second_card=second_card,
            spieler_was_first=view_first_player.ist_spieler,
        )
        logging.info(f"Player {view_third_player.player_index + 1} plays {third_card}")
        logging.debug(
            f"Cards in Player {view_third_player.player_index + 1}'s hand were {view_third_player.current_hand}"
        )
        self.state.verify_valid_play(
            first_card, third_card, view_third_player.player_index
        )
        self.state.observe_play(view_third_player.player_index, third_card)

        self.state.evaluate_trick(first_card, second_card, third_card)

    def get_player_hand(self, player_index: int) -> Hand:
        return self.state.get_player_view(player_index).current_hand
