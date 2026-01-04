from typing import List

from src.enums import GameType
from .card import Card

def get_valid_suit_cards(cards: List[Card], suit: str = None, is_trump: bool = False, game: GameType = GameType.NOTYETSET) -> List[Card]:
    """Returns a list of cards from the given suit."""
    valid_cards = []
    if suit:
        valid_cards += [card for card in cards if card.suit == suit and (card.rank != 'J' or game == GameType.NULL)]

    if is_trump:
        valid_cards += [card for card in cards if card.rank == 'J']

    return valid_cards

def get_trump_suit_from_game(game: GameType) -> str:
    """Returns the trump suit for the given game type."""
    if game in (GameType.CLUBS, GameType.SPADES, GameType.HEARTS, GameType.DIAMONDS):
        return game.value
    return ""

def determine_multiplier(jacks: List[Card]) -> int:
        # mit / ohne n, spiel n + 1
        mit = 0
        ohne = 0
        for suit in Card.SUITS:
            if Card(suit, 'J') in jacks:
                mit += 1
            else:
                break

        for suit in Card.SUITS:
            if Card(suit, 'J') not in jacks:
                ohne += 1
            else:
                break

        return max(mit, ohne) + 1