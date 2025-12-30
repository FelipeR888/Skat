from src.enums import GameType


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

    def __eq__(self, other):
        if not isinstance(other, Card):
            return NotImplemented
        return self.suit == other.suit and self.rank == other.rank

    def __hash__(self):
        return hash((self.suit, self.rank))

    def is_trump(self, game: GameType) -> bool:
        if game != GameType.NULL:
            return self.rank == 'J' or self.suit == game.value
        else:
            return False