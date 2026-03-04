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
        """Set the player's initial hand and remove those cards from unknown cards."""
        for card in hand.cards:
            self.unknown_cards.discard(card)
        self.current_hand = hand
        self.original_hand = list(hand.cards)

    def set_game_type(self, game_type: GameType) -> None:
        """Set the game type being played."""
        self.game_type = game_type

    def take_skat(
        self, original_skat: list[Card], gedrueckte_karten: list[Card], hand: Hand
    ) -> None:
        """Update player state after taking the skat and discarding cards.

        This method is called for the declarer (Spieler) when they pick up the skat,
        discard two cards, and update their hand. The discarded cards' points are
        immediately credited to the player's score.

        Args:
            original_skat: The two cards from the skat.
            gedrueckte_karten: The two cards discarded (Drücken) by the player.
            hand: The player's final hand after adding skat and discarding.
        """
        for card in original_skat:
            self.unknown_cards.remove(card)
        self.add_points(
            sum(Card.RANK_POINT_VALUE[card.rank] for card in gedrueckte_karten)
        )
        # The Players hand after _druecken_ is the relevant state for scoring at the end
        self.current_hand = hand
        self.original_hand = list(hand.cards)
        self.ist_spieler = True

    def play(self, card: Card) -> None:
        """Remove a card from the player's current hand (the player plays it)."""
        self.current_hand.cards.remove(card)

    def observe_play(self, card: Card) -> None:
        """Update unknown cards when a card is played (by any player)."""
        self.unknown_cards.discard(card)

    def add_points(self, points: int) -> None:
        """Add points to the player's score.

        Args:
            points: The number of points to add (typically from trick cards).
        """
        self.score += points

    def get_playable_card_anspielen(self) -> Card:
        """Determine the optimal card to lead (play first) in a trick.

        Strategy depends on game type and player role:
        - NULL: Play the lowest card of longest suit
        - Regular games: Try to lead the highest card in non-trump suits,
          or lead a low trump to draw out higher trumps if Spieler

        Returns:
            The card to lead the trick.

        Raises:
            ValueError: If player has no cards in hand.
        """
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
        """Determine which trump to lead when drawing out opposing trumps.

        Strategy:
        - Lead highest trump if possessed
        - Lead a Jack if other high trumps (A or 10) are unknown
        - Lead a low trump otherwise

        Args:
            trump_suit: The suit that is trump in the current game.

        Returns:
            A trump card to lead, or None if no trumps in hand.
        """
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
        """Return the optimal card to play in a null game where avoiding tricks is the goal.

        In null games:
        - If must play a suit (muss_zugeben=True): play the lowest card of longest suit
        - If can play any card (muss_zugeben=False): play the highest card of shortest suit

        Args:
            playable_cards: List of cards that can be legally played.
            muss_zugeben: Whether the player must follow suit (default True).

        Returns:
            The optimal card to play in null game.
        """
        # returns the optimal card to play in a null game, where the goal is to avoid taking tricks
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
        """Return the optimal card to play as the second or third player in a trick.

        Evaluates the current trick state and uses different strategies depending on
        whether the player is the Spieler (declarer) or an opponent, and whether
        following suit is required.

        Args:
            first_card: The card led to the trick.
            second_card: The second card played (if this is the third player), defaults to None.
            spieler_was_first: Whether the Spieler led the trick, defaults to False.

        Returns:
            The optimal card to play in response to the trick.
        """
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
        """Determine the optimal card to play as the Spieler (declarer) responding to a trick.

        Strategy:
        - Play highest card if available
        - Otherwise, if trump was led and can't win, play low card
        - If trump wasn't led and has free play: win if >6 points, else discard low
        - If must follow suit but can't win, play low card

        Args:
            playable_cards: List of cards that can be legally played.
            cards_in_current_trick: Cards already played in this trick.
            highest_card: Highest card of led suit if player has it, else None.
            muss_zugeben: Whether the player must follow suit.
            trumpf_angespielt: Whether trump was led to the trick.

        Returns:
            The optimal card for the Spieler to play.
        """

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
        """Determine the optimal card to play as a non-declarer (Nicht-Spieler) responding to a trick.

        Strategy adapts based on who led and who is currently winning:
        - If Spieler led: try to win or schmieren (add points if teammate is winning)
        - If Nicht-Spieler led first: support teammate or try to beat Spieler
        - If third player: assess if teammate can win or if Spieler will win anyway

        Args:
            playable_cards: List of cards that can be legally played.
            cards_in_current_trick: Cards already played in this trick.
            spieler_was_first: Whether the Spieler led the trick.

        Returns:
            The optimal card for the non-declarer to play.
        """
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
        """Select the least valuable card to play from a list of playable cards.

        Uses the Hand's quantify_usefulness_of_card method to determine which card
        provides the least value to keep in hand (either lowest point value or lowest utility).

        Args:
            playable_cards: List of cards that can be legally played.
            avoid_points: If True, prioritize playing high-point cards; if False, prioritize keeping them.

        Returns:
            The card with the lowest usefulness value.
        """
        return min(
            playable_cards,
            key=lambda card: Hand(self.original_hand).quantify_usefulness_of_card(
                card, self.game_type, avoid_points=avoid_points
            ),
        )

    def _higher_card_unknown(self, first_card: Card) -> bool:
        """Check if there's any unknown card that could beat the given card.

        Args:
            first_card: The card to check against.

        Returns:
            True if any unknown card would win against first_card, False otherwise.
        """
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
        """Determine if the player has the highest card of a given suit.

        Checks against both cards currently in the trick and unknown cards to verify
        if a specific card is guaranteed to win the trick.

        Args:
            suit: The suit to check (e.g., 'Clubs', 'Hearts').
            is_trump: Whether the suit is trump (affects card ranking).
            cards_in_current_trick: Cards already played in this trick, defaults to None.

        Returns:
            The highest card of the suit if available and it would win, None otherwise.
        """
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
        """Attempt to win a trick (stechen) by playing the best card that wins.

        Evaluates which cards can win the trick and selects the best one among them
        (using least valuable to minimize waste). If no card can win, plays the
        least valuable card available.

        Args:
            playable_cards: List of cards that can be legally played.
            cards_in_current_trick: Cards already played in this trick.

        Returns:
            The best card to play to win the trick, or the least valuable if winning is impossible.
        """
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
