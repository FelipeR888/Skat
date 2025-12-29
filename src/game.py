from .deck import Deck
import random


class Game:
    def __init__(self, dealer: int = 0):
        self.deck = Deck()
        self.dealer = dealer

        self.deck.shuffle()
        self.hands, self.skat = self.deck.deal()
        self.player1_hand, self.player2_hand, self.player3_hand = self.hands

    def reizen(self, dealer: int) -> tuple[int, int]:
        """Perform the Reizen (bidding) phase.

        Starting with player (dealer + 2) bidding against player (dealer + 1),
        iterate through standard reizen values. When a listener's max reizwert is
        exceeded, they pass and roles swap. Continue until one player passes.

        Returns:
            (declarer_index, winning_bid): tuple of the winning player index and bid value.
        """
        REIZEN_VALUES = [18, 20, 22, 23, 24, 27, 30, 33, 35, 36, 40, 44, 46, 48, 50, 55, 59, 60, 72, 96, 120, 144, 168, 192, 216, 240]
        
        _, reizwert1 = self.player1_hand.determine_reizwert()
        _, reizwert2 = self.player2_hand.determine_reizwert()
        _, reizwert3 = self.player3_hand.determine_reizwert()
        self.bids = [reizwert1, reizwert2, reizwert3]

        if self.bids == [0, 0, 0]:
            print("[Reizen] All players passed. No declarer.")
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

        print(f"[Reizen] Player {winner + 1} wins the bid with value {reizwert}.")
        return winner, reizwert
    

    def _reizen_one_value(self, bidder, listener, value):
        # Simulate one reizen value between bidder and listener
        # Return the winner (bidder or listener) or the value if bid accepted
        if value > self.bids[bidder]:
            print(f"[Reizen] Player {bidder + 1} does not want to bid further and passes.")
            return listener
        else:
            print(f"[Reizen] Player {bidder + 1} bids {value} to Player {listener + 1}")
            if value <= self.bids[listener]:
                print(f"[Reizen] Player {listener + 1} accepts the bid.")
                return value
            else:
                print(f"[Reizen] Player {listener + 1} passes.")
                return bidder


    def play(self):
        player_index, winning_bid = self.reizen(self.dealer)
        if player_index == -1:
            print("No game will be played this round.")
            return

        declarer_hand = self.hands[player_index]
        print(f"Player {player_index + 1} adds the Skat into their Hand.")
        declarer_hand.cards.extend(self.skat)
        game, value = declarer_hand.determine_reizwert()

        if value < winning_bid:
            print(f"Player {player_index + 1} cannot meet the winning bid of {winning_bid} with their chosen game {game} ({value}).")
            return
        declarer_hand.druecken(game, self.skat)

        
