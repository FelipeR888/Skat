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


def determine_winning_card(game: GameType, trick_cards: List[Card]) -> Card:
    winning_card = trick_cards[0]
    for card in trick_cards[1:]:
        if card.is_trump(game):
            if not winning_card.is_trump(game):
                winning_card = card
            elif winning_card.rank == 'J' and (card.rank != 'J' or winning_card.suit_index() > card.suit_index()):
                winning_card = card
            elif winning_card.suit_index() > card.suit_index() and card.rank != 'J':
                winning_card = card
        else:
            if not winning_card.is_trump(game) and card.suit == winning_card.suit and card.rank_index(game) > winning_card.rank_index(game):
                winning_card = card
    return winning_card
