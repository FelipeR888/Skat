from enum import Enum
from .deck import Deck
import logging
from .state import GameState

class GameType(Enum):
    GRAND = 'Grand'
    NULL = 'Null'
    CLUBS = 'Clubs'
    SPADES = 'Spades'
    HEARTS = 'Hearts'
    DIAMONDS = 'Diamonds'
    PASS = 'Pass'
    SURRENDER = 'Surrender'

class Game:
    def __init__(self, dealer: int = 0):
        self.deck = Deck()
        self.dealer = dealer

        self.deck.shuffle()
        self.hands, self.skat = self.deck.deal()
        # track game state from each player's perspective
        self.state = GameState(num_players=len(self.hands))
        self.state.register_deal(self.hands, self.skat)

    def reizen(self, dealer: int) -> tuple[int, int]:
        """Perform the Reizen (bidding) phase.

        Starting with player (dealer + 2) bidding against player (dealer + 1),
        iterate through standard reizen values. When a listener's max reizwert is
        exceeded, they pass and roles swap. Continue until one player passes.

        Returns:
            (declarer_index, winning_bid): tuple of the winning player index and bid value.
        """
        REIZEN_VALUES = [18, 20, 22, 23, 24, 27, 30, 33, 35, 36, 40, 44, 46, 48, 50, 55, 59, 60, 72, 96, 120, 144, 168, 192, 216, 240]
        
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

        logging.info(f"[Reizen] Player {winner + 1} wins the bid with value {reizwert}.")
        return winner, reizwert
    

    def _reizen_one_value(self, bidder, listener, value):
        # Simulate one reizen value between bidder and listener
        # Return the winner (bidder or listener) or the value if bid accepted
        if value > self.bids[bidder]:
            logging.info(f"[Reizen] Player {bidder + 1} does not want to bid further and passes.")
            return listener
        else:
            logging.info(f"[Reizen] Player {bidder + 1} bids {value} to Player {listener + 1}")
            if value <= self.bids[listener]:
                logging.info(f"[Reizen] Player {listener + 1} accepts the bid.")
                return value
            else:
                logging.info(f"[Reizen] Player {listener + 1} passes.")
                return bidder


    def play(self):
        player_index, winning_bid = self.reizen(self.dealer)
        if player_index == -1:
            logging.info("No game will be played this round.")
            return

        declarer_hand = self.hands[player_index]
        logging.info(f"Player {player_index + 1} will add the Skat into their Hand choose what game is played.")
        declarer_hand.take_skat_and_determine_game(self.skat, winning_bid)

    

    def play_round(self):
        pass


    def get_player_hand(self, player_index: int):
        return self.hands[player_index]
