from typing import List
from .enums import GameType


def get_suits() -> List[str]:
    return ["Clubs", "Spades", "Hearts", "Diamonds"]


def get_ranks(game: GameType = GameType.NOTYETSET) -> List[str]:
    # in NULL games, the default card order is different, with the 10 being sorted into the numbers
    if game != GameType.NULL:
        return ["7", "8", "9", "J", "Q", "K", "10", "A"]
    else:
        return ["7", "8", "9", "10", "J", "Q", "K", "A"]


class Card:
    """
    Baseclass for a single card in the Skat game.
    It has a suit and a rank, and provides methods to determine its properties based on the game type.
    """

    SUITS = get_suits()
    RANKS = get_ranks()

    SUIT_BASE_VALUE = {
        GameType.CLUBS: 12,
        GameType.SPADES: 11,
        GameType.HEARTS: 10,
        GameType.DIAMONDS: 9,
        GameType.GRAND: 24,
        GameType.NULL: 23,
    }
    RANK_POINT_VALUE = {
        "7": 0,
        "8": 0,
        "9": 0,
        "10": 10,
        "J": 2,
        "Q": 3,
        "K": 4,
        "A": 11,
    }

    def __init__(self, suit: str, rank: str):
        if suit not in get_suits():
            raise ValueError(f"Invalid suit: {suit}")
        if rank not in get_ranks():
            raise ValueError(f"Invalid rank: {rank}")
        self.suit = suit
        self.rank = rank

    def __repr__(self):
        return f"{self.rank} of {self.suit}"

    def __eq__(self, other):
        if not isinstance(other, Card):
            return NotImplemented
        return self.suit == other.suit and self.rank == other.rank

    def __hash__(self):
        return hash((self.suit, self.rank))

    def suit_index(self):
        return get_suits().index(self.suit)

    def rank_index(self, game: GameType = GameType.NOTYETSET):
        return get_ranks(game).index(self.rank)

    def is_trump(self, game: GameType) -> bool:
        # determines if a card is a trump based on the game type
        if game != GameType.NULL:
            return self.rank == "J" or self.suit == game.value
        else:
            return False
