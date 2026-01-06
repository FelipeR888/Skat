from email.utils import specialsre

from .card import Card
from .enums import GameType
from .hand import Hand
from .utilities import (
    determine_winning_card,
    get_trump_suit_from_game,
    get_valid_suit_cards,
)

import logging


class PlayerView:
    """
    Represents a single player's perspective: which cards they know about and their score.
    Contains the functions to determine which card to play based on the current knowledge.
    """

    def __init__(self, player_index: int, all_cards: set[Card]):
        self.player_index = player_index
        self.game_type: GameType = GameType.NOTYETSET
        self.current_hand: Hand | None = None
        self.original_hand: Hand | None = None
        # Cards that are still in play (not yet played) from this player's perspective
        # initialized to all cards
        self.unknown_cards: set[Card] = set(all_cards)
        self.score: int = 0
        self.ist_spieler: bool = False

    def set_hand(self, hand: Hand) -> None:
        for card in hand.cards:
            self.unknown_cards.discard(card)
        self.current_hand = hand
        self.original_hand = list(hand.cards)

    def set_game_type(self, game_type: GameType) -> None:
        self.game_type = game_type

    def take_skat(
        self, original_skat: list[Card], gedrueckte_karten: list[Card], hand: Hand
    ) -> None:
        for card in original_skat:
            self.unknown_cards.remove(card)
        self.add_points(
            sum(Card.RANK_POINT_VALUE[card.rank] for card in gedrueckte_karten)
        )
        # Die Hand nach dem Drücken ist die für die Wertung am Ende entscheidende
        self.current_hand = hand
        self.original_hand = list(hand.cards)
        self.ist_spieler = True

    def play(self, card: Card) -> None:
        self.current_hand.cards.remove(card)

    def observe_play(self, card: Card) -> None:
        self.unknown_cards.discard(card)

    def add_points(self, points: int) -> None:
        self.score += points

    def get_playable_card_anspielen(self) -> Card:
        if not self.current_hand.cards:
            raise ValueError("No cards left in hand to play.")

        if self.game_type == GameType.NULL:
            return self.get_playable_card_null(self.current_hand.cards)

        trump_suit = get_trump_suit_from_game(self.game_type)
        if self.ist_spieler:
            # While the non-players have trumps, the player wants to draw them out
            trumpf_draussen = [
                card for card in self.unknown_cards if card.is_trump(self.game_type)
            ]
            if trumpf_draussen:
                logging.debug(
                    f"Player {self.player_index + 1} knows that trumps are still out there: {trumpf_draussen}. Since they are the Spieler, they will try to draw them out."
                )
                play_trump = self._anspiel_trumpf_ziehen(trump_suit)
                if play_trump:
                    return play_trump
            else:
                logging.debug(
                    f"Player {self.player_index + 1} knows that no trumps are left."
                )

        for suit in Card.SUITS:
            if suit == trump_suit:
                continue
            highest_suit_card = self._have_highest_card_in_suit(suit)
            if highest_suit_card:
                logging.debug(
                    f"Player {self.player_index + 1} has the highest remaining card in suit {suit} and will lead it."
                )
                return highest_suit_card

        logging.debug(
            f"Player {self.player_index + 1} does not have the highest card in any non-trump suit. They will play their safest card."
        )
        return self._get_least_valuable_card_to_play(
            self.current_hand.cards, avoid_points=True
        )

    def _anspiel_trumpf_ziehen(self, trump_suit) -> Card | None:
        trumps_in_hand = [
            card for card in self.current_hand.cards if card.is_trump(self.game_type)
        ]
        if not trumps_in_hand:
            return None

        highest_card = self._have_highest_card_in_suit(trump_suit, is_trump=True)
        if highest_card:
            logging.debug(
                "I have the highest remaining trump and will lead it to draw out other trumps."
            )
            return highest_card
        elif "J" in [card.rank for card in trumps_in_hand] and (
            Card(trump_suit, "A") in self.unknown_cards
            or Card(trump_suit, "10") in self.unknown_cards
        ):
            logging.debug(
                "I do not have the highest trump but i know there are high-point trumps out there, so i will play a jack"
            )
            return [card for card in trumps_in_hand if card.rank == "J"][0]
        else:
            logging.debug(
                "I want to draw out the higher trumps, so i will play a low trump with low points."
            )
            return self._get_least_valuable_card_to_play(
                trumps_in_hand, avoid_points=True
            )

    def get_playable_card_null(
        self, playable_cards: list[Card], muss_zugeben: bool = True
    ) -> Card:
        suit_counts = dict.fromkeys(Card.SUITS, 0)

        for c in self.current_hand.cards:
            suit_counts[c.suit] += 1

        possible_suits = (c.suit for c in playable_cards)

        if muss_zugeben:
            # play lowest card of longest suit
            longest_suit = max(possible_suits, key=lambda s: suit_counts.get(s, 0))
            suit_cards = [card for card in playable_cards if card.suit == longest_suit]
            return min(suit_cards, key=lambda card: card.rank_index(game=GameType.NULL))
        else:
            # highest card of shortest suit
            shortest_suit = min(possible_suits, key=lambda s: suit_counts.get(s, 0))
            suit_cards = [card for card in playable_cards if card.suit == shortest_suit]
            return max(suit_cards, key=lambda card: card.rank_index(game=GameType.NULL))

    def get_playable_card_zugeben(
        self,
        first_card: Card,
        second_card: Card = None,
        spieler_was_first: bool = False,
    ) -> Card:
        cards_in_current_trick = (
            [first_card, second_card] if second_card else [first_card]
        )
        trumpf_angespielt = first_card.is_trump(self.game_type)
        muss_zugeben = True
        playable_cards = get_valid_suit_cards(
            self.current_hand.cards, first_card.suit, trumpf_angespielt, self.game_type
        )
        if not playable_cards:
            muss_zugeben = (
                False  # no card of the first cards color --> can play any card
            )
            playable_cards = self.current_hand.cards

        if self.game_type == GameType.NULL:
            return self.get_playable_card_null(playable_cards)

        highest_card = self._have_highest_card_in_suit(
            first_card.suit,
            is_trump=trumpf_angespielt,
            cards_in_current_trick=cards_in_current_trick,
        )

        if self.ist_spieler:
            return self._get_playable_card_zugeben_spieler(
                playable_cards,
                cards_in_current_trick,
                highest_card,
                muss_zugeben,
                trumpf_angespielt,
            )
        else:
            if highest_card and not trumpf_angespielt:
                logging.debug(
                    f"I have the highest remaining card of the lead color {highest_card} so i will play it."
                )
                return highest_card
            return self._get_playable_card_zugeben_nichtspieler(
                playable_cards, cards_in_current_trick, spieler_was_first
            )

    def _get_playable_card_zugeben_spieler(
        self,
        playable_cards: list[Card],
        cards_in_current_trick: list[Card],
        highest_card: Card | None,
        muss_zugeben: bool,
        trumpf_angespielt: bool,
    ) -> Card:
        if highest_card:
            logging.debug("I have the highest card of the suit, i will play it.")
            return highest_card
        elif not muss_zugeben and not trumpf_angespielt:
            if len(cards_in_current_trick) == 2:
                points_played = (
                    Card.RANK_POINT_VALUE[cards_in_current_trick[0].rank]
                    + Card.RANK_POINT_VALUE[cards_in_current_trick[1].rank]
                )
                if points_played > 6:  # Try to win the trick by
                    logging.debug(
                        "I will try to win the trick. If i can't ill discard something low."
                    )
                    return self._stechen(playable_cards, cards_in_current_trick)
                else:  # Abspatzen
                    logging.debug(
                        "There are hardly any points in the trick. I will use it to get rid of a bad card."
                    )
                    return self._get_least_valuable_card_to_play(
                        playable_cards, avoid_points=True
                    )
            else:
                logging.debug(
                    "I will try to win the trick. If i cant ill discard something low. The other player will still add another card."
                )
                return self._stechen(playable_cards, cards_in_current_trick)
        else:  # Cant win the trick, play worst card
            logging.debug(
                "I can not play a trump card and don't have the highest card of the suit. I will play something low."
            )
            return self._get_least_valuable_card_to_play(
                playable_cards, avoid_points=True
            )

    def _get_playable_card_zugeben_nichtspieler(
        self,
        playable_cards: list[Card],
        cards_in_current_trick: list[Card],
        spieler_was_first: bool,
    ) -> Card:
        if spieler_was_first:
            if len(cards_in_current_trick) == 2:
                if (
                    determine_winning_card(self.game_type, cards_in_current_trick)
                    == cards_in_current_trick[0]
                ):
                    logging.debug(
                        "The Spieler is currently winning, so i will try to win the trick. If i can't i will discard a low point card."
                    )
                    return self._stechen(playable_cards, cards_in_current_trick)
                else:
                    # Schmieren
                    logging.debug(
                        "My teammate has won the trick, so i will try to add points."
                    )
                    return self._get_least_valuable_card_to_play(
                        playable_cards, avoid_points=False
                    )
            else:
                logging.debug(
                    "The Spieler is has played first, so i will try to win the trick. If i can't i will discard a low point card."
                )
                return self._stechen(playable_cards, cards_in_current_trick)
        elif len(cards_in_current_trick) == 2:
            if (
                determine_winning_card(self.game_type, cards_in_current_trick)
                == cards_in_current_trick[0]
            ):
                # Schmieren
                logging.debug(
                    "My teammate has won the trick, so i will try to add points."
                )
                return self._get_least_valuable_card_to_play(
                    playable_cards, avoid_points=False
                )
            else:
                logging.debug(
                    "The Spieler is currently winning, so i will try to win the trick. If i can't i will discard a low point card."
                )
                return self._stechen(playable_cards, cards_in_current_trick)
        elif self._higher_card_unknown(cards_in_current_trick[0]):
            logging.debug(
                "Spieler is last and will probably get the trick, best play a low card."
            )
            return self._get_least_valuable_card_to_play(
                playable_cards, avoid_points=True
            )
        else:
            logging.debug(
                "My Teammate has played the highest remaining card of the suit, so i can add points."
            )
            return self._get_least_valuable_card_to_play(
                playable_cards, avoid_points=False
            )

    def _get_least_valuable_card_to_play(
        self, playable_cards: list[Card], avoid_points: bool
    ) -> Card:
        return min(
            playable_cards,
            key=lambda card: Hand(self.original_hand).quantify_usefulness_of_card(
                card, self.game_type, avoid_points=avoid_points
            ),
        )

    def _higher_card_unknown(self, first_card: Card) -> bool:
        for card in self.unknown_cards:
            if determine_winning_card(self.game_type, [first_card, card]) != first_card:
                return True
        return False

    def _have_highest_card_in_suit(
        self,
        suit: str,
        is_trump: bool = False,
        cards_in_current_trick: list[Card] | None = None,
    ) -> Card | None:
        # Check if there are any unknown cards in the same suit with higher rank, if not return the highest card
        cards = get_valid_suit_cards(
            self.current_hand.cards, suit, is_trump, self.game_type
        )
        if not cards:
            return None

        if is_trump and "J" in [card.rank for card in cards]:
            highest_card = min(
                [card for card in cards if card.rank == "J"],
                key=lambda c: c.suit_index(),
            )
        else:
            highest_card = max(cards, key=lambda c: c.rank_index())

        cards_to_compare = cards_in_current_trick or [] + list(self.unknown_cards)
        for unknown_card in cards_to_compare:
            if is_trump and unknown_card.rank == "J":
                if unknown_card.suit_index() > highest_card.suit_index():
                    return None
            if (
                unknown_card.suit == suit
                and unknown_card.rank_index() > highest_card.rank_index()
            ):
                return None

        return highest_card

    def _stechen(
        self, playable_cards: list[Card], cards_in_current_trick: list[Card]
    ) -> Card:
        # Try to win the trick by beating the existing cards. If that is not possible, return the least valuable card.
        winning_cards = []
        for card in playable_cards:
            if (
                determine_winning_card(self.game_type, cards_in_current_trick + [card])
                == card
            ):
                winning_cards.append(card)

        if winning_cards:
            logging.debug(f"I could play any of {winning_cards} to win the trick.")
            return self._get_least_valuable_card_to_play(
                winning_cards, avoid_points=False
            )
        else:
            logging.debug("I do not have any card that would win the trick.")
            return self._get_least_valuable_card_to_play(
                playable_cards, avoid_points=True
            )
