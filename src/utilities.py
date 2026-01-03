from typing import List

from src.enums import GameType
from .card import Card

def get_valid_suit_cards(cards: List[Card], suit: str = None, is_trump: bool = False, null_game: bool = False) -> List[Card]:
    """Returns a list of cards from the given suit."""
    valid_cards = []
    if suit:
        valid_cards += [card for card in cards if card.suit == suit and (card.rank != 'J' or null_game)]

    if is_trump:
        valid_cards += [card for card in cards if card.rank == 'J']

    return valid_cards

def get_trump_suit_from_game(game: GameType) -> str:
    """Returns the trump suit for the given game type."""
    if game in (GameType.CLUBS, GameType.SPADES, GameType.HEARTS, GameType.DIAMONDS):
        return game.value
    return ""