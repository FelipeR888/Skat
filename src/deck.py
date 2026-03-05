import logging

from .card import Card
from .hand import Hand


class Deck:
    # Baseclass for a Full Deck of Skat cards.

    def __init__(self):
        self.cards = [Card(suit, rank) for suit in Card.SUITS for rank in Card.RANKS]

    def shuffle(self):
        import random

        random.shuffle(self.cards)

    def deal(
        self, num_players: int = 3, cards_per_player: int = 10, skat_size: int = 2
    ):
        """Deals 10 Cards to each of the 3 players and 2 cards to the Skat."""
        if num_players * cards_per_player + skat_size != len(self.cards):
            raise ValueError("Incorrect deal configuration for Skat deck.")
        hands = [
            Hand(self.cards[i * cards_per_player : (i + 1) * cards_per_player])
            for i in range(num_players)
        ]
        skat = self.cards[-skat_size:]
        for i, hand in enumerate(hands):
            logging.debug(f" Hand {i} consists of the following cards: {hand}")
        logging.debug(f"Skat is {skat}")
        return hands, skat
