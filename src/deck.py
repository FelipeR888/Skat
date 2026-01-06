from typing import List
import logging

from .card import Card
from .hand import Hand


class Deck:
    def __init__(self):
        self.cards = [Card(suit, rank) for suit in Card.SUITS for rank in Card.RANKS]

    def shuffle(self):
        import random

        random.shuffle(self.cards)

    def deal(self, num_players=3, cards_per_player=10, skat_size=2):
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

    @staticmethod
    def test_complete_deck(hands: List[Hand], skat: List[Card]):
        all_cards = []
        for hand in hands:
            all_cards.extend(hand.cards)
        all_cards.extend(skat)
        assert len(all_cards) == 32, f"Expected 32 cards, got {len(all_cards)}"
        card_set = {(card.suit, card.rank) for card in all_cards}
        assert len(card_set) == 32, f"Expected 32 unique cards, got {len(card_set)}"
        print("Test passed: All 32 cards are present and unique.")
