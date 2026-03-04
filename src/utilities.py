from typing import List

from .enums import GameType
from .card import Card


def get_valid_suit_cards(
    cards: List[Card],
    suit: str = None,
    is_trump: bool = False,
    game: GameType = GameType.NOTYETSET,
) -> List[Card]:
    """Return valid cards of a suit that can be played given the game rules."""
    valid_cards = []
    if suit:
        valid_cards += [
            card
            for card in cards
            if card.suit == suit and (card.rank != "J" or game == GameType.NULL)
        ]

    if is_trump:
        valid_cards += [card for card in cards if card.rank == "J"]

    return valid_cards


def get_trump_suit_from_game(game: GameType) -> str:
    """Returns the trump suit for the given game type."""
    if game in (GameType.CLUBS, GameType.SPADES, GameType.HEARTS, GameType.DIAMONDS):
        return game.value
    return ""


def determine_multiplier(jacks: List[Card]) -> int:
    """With (mit) or without (ohne) the top n jacks, the multiplier is n+1,
       depending on whether you have or lack more of the top jacks."""
    mit = 0
    ohne = 0
    for suit in Card.SUITS:
        if Card(suit, "J") in jacks:
            mit += 1
        else:
            break

    for suit in Card.SUITS:
        if Card(suit, "J") not in jacks:
            ohne += 1
        else:
            break

    return max(mit, ohne) + 1


def determine_winning_card(game: GameType, trick_cards: List[Card]) -> Card:
    """Determine which card wins a trick according to Skat rules.

    Skat trick rules:
    1. Trump cards always beat non-trump cards
    2. Among trumps: Jacks are highest (in order Club > Spade > Heart > Diamond)
    3. Among non-trump cards: higher rank of the led suit wins
    4. Cards of a different suit than led (non-trump) cannot win
    """
    winning_card = trick_cards[0]
    for card in trick_cards[1:]:
        if card.is_trump(game):
            if not winning_card.is_trump(game):
                winning_card = card  # trump vs non-trump
            elif winning_card.rank != "J" and card.rank == "J":
                winning_card = card  # jack vs non-jack
            elif (
                winning_card.rank == "J"
                and card.rank == "J"
                and winning_card.suit_index() > card.suit_index()
            ):
                winning_card = card  # higher jack
            elif (
                winning_card.rank_index(game) < card.rank_index(game)
                and card.rank != "J"
            ):
                winning_card = card  # higher rank
        else:
            if (
                not winning_card.is_trump(game)
                and card.suit == winning_card.suit
                and card.rank_index(game) > winning_card.rank_index(game)
            ):
                winning_card = card  # both non-trumps, higher number of same suit.
                # If winning card has already changed to the second card, the suit either stayed the same or became the trump suit so this still works
    return winning_card
