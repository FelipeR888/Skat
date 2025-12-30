from typing import List

from .game import GameType
from .hand import Hand

class Card:
    SUITS = ['Clubs', 'Spades', 'Hearts', 'Diamonds']
    RANKS = ['7', '8', '9', '10', 'J', 'Q', 'K', 'A']

    SUITE_BASE_VALUE = {GameType.CLUBS: 12, GameType.SPADES: 11, GameType.HEARTS: 10, GameType.DIAMONDS: 9, GameType.GRAND: 24, GameType.NULL: 23}
    RANK_POINT_VALUE = {'7': 0, '8': 0, '9': 0, '10': 10, 'J': 2, 'Q': 3, 'K': 4, 'A': 11}

    JACK_ORDER = [('Clubs', 'J'), ('Spades', 'J'), ('Hearts', 'J'), ('Diamonds', 'J')]

    def __init__(self, suit, rank):
        if suit not in Card.SUITS:
            raise ValueError(f"Invalid suit: {suit}")
        if rank not in Card.RANKS:
            raise ValueError(f"Invalid rank: {rank}")
        self.suit = suit
        self.rank = rank

    def __repr__(self):
        return f"{self.rank} of {self.suit}"

    def suit_index(self):
        return Card.SUITS.index(self.suit)

    def rank_index(self):
        return Card.RANKS.index(self.rank)
    
    def is_trump(self, game: GameType) -> bool:
        if game != GameType.NULL:
            return self.rank == 'J' or self.suit == game.value
        else: 
            return False


class Deck:
    def __init__(self):
        self.cards = [Card(suit, rank) for suit in Card.SUITS for rank in Card.RANKS]

    def shuffle(self):
        import random
        random.shuffle(self.cards)

    def deal(self, num_players=3, cards_per_player=10, skat_size=2):
        if num_players * cards_per_player + skat_size != len(self.cards):
            raise ValueError("Incorrect deal configuration for Skat deck.")
        hands = [Hand(self.cards[i*cards_per_player:(i+1)*cards_per_player]) for i in range(num_players)]
        skat = self.cards[-skat_size:]
        return hands, skat
    
    def test_complete_deck(self, hands: List[Hand], skat: List[Card]):
            all_cards = []
            for hand in hands:
                all_cards.extend(hand.cards)
            all_cards.extend(skat)
            assert len(all_cards) == 32, f"Expected 32 cards, got {len(all_cards)}"
            card_set = {(card.suit, card.rank) for card in all_cards}
            assert len(card_set) == 32, f"Expected 32 unique cards, got {len(card_set)}"
            print("Test passed: All 32 cards are present and unique.")
