import logging
from typing import List

from .utilities import determine_multiplier
from .enums import GameType
from .card import Card


class Hand:
    # Represents a player's hand of cards and provides methods to evaluate it.

    def __init__(self, cards):
        self.cards = list(cards)

    def show(self):
        # Order by suit, then rank
        ordered = sorted(self.cards, key=lambda c: (c.suit_index(), c.rank_index()))
        for card in ordered:
            print(card)

    def __repr__(self):
        ordered = sorted(self.cards, key=lambda c: (c.suit_index(), c.rank_index()))
        return ", ".join(str(card) for card in ordered)

    @staticmethod
    def _determine_multiplier(jacks: List[Card]) -> int:
        # with or without the top n jacks, the multiplier is n+1,
        # depending on whether you have or lack more of the top jacks.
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

    def _farbe_frei(self, suit: str) -> bool:
        # counts if the hand has no non-jack cards of a given suit
        for card in self.cards:
            if card.suit == suit and card.rank != "J":
                return False
        return True

    def _get_nr_farben_frei(self) -> int:
        # counts the number of suits for which the hand has no non-jack cards
        count = 0
        for suit in Card.SUITS:
            if self._farbe_frei(suit):
                count += 1
        return count

    def _count_bad_cards(self, suit: str = None) -> int:
        # non-trumps without the corresponding ace are bad cards as you are likely to lose the trick in which these are played.
        # this function counts the number of such cards, either for a given suit or across all suits if no suit is specified.
        count = 0
        for card in self.cards:
            if card.rank in ("J", "A") or card.suit == suit:
                continue
            elif Card(card.suit, "A") not in self.cards:
                count += 1
        return count

    def _evaluate_null_danger(self, suit: str) -> bool:
        """
        This function evaluates whether a given suit is dangerous for a Null game.
        It returns True if the suit is considered dangerous, and False otherwise.
        There is a common saying "Sieben Neun Bauer steht wie eine Mauer".
        Which tells you that if you have the 7, 9 and J of a single suit, this suit is safe for a Null game.
        """

        suit_cards = [c.rank for c in self.cards if c.suit == suit]
        if len(suit_cards) == 0:
            return False
        elif "7" not in suit_cards:
            return True
        elif "8" not in suit_cards and "9" not in suit_cards and len(suit_cards) > 1:
            return True
        elif (
            "10" in suit_cards
            or "J" in suit_cards
            or ("8" in suit_cards and "9" in suit_cards)
            or len(suit_cards) <= 2
        ):
            return False
        return True

    def _evaluate_suit_game(
        self, suit: str, jacks: List[Card], aces: List[Card], nr_farben_frei: int
    ) -> int:
        """
        this evaluates a game where the given suit is trump, quantifying the strength of the hand for this game type.
        the heuristic applied is based on the following considerations:
        Jacks --> very good, suit trumps --> good, aces --> good, farben frei --> good,
        cards from suit without ace --> bad, but you can get rid of up to 2 of them by druecken, so only count the excess as bad.
        """

        suit_trumps = [c for c in self.cards if c.suit == suit and c.rank != "J"]
        value = (
            2 * len(jacks)
            + len(suit_trumps)
            + len(aces)
            + nr_farben_frei
            - (max(0, self._count_bad_cards(suit) - 2))
        )
        logging.debug(f"Determined strength of Hand for suit game {suit}: {value}")
        return value

    def _evaluate_grand(
        self, jacks: List[Card], aces: List[Card], nr_farben_frei: int
    ) -> int:
        """
        this evaluates a Grand game, quantifying the strength of the hand for this game type.
        Jacks --> very good, aces --> pretty good, farben frei --> good,
        cards from suit without ace --> very bad
        """
        value = (
            3 * len(jacks)
            + 2 * len(aces)
            + nr_farben_frei
            - 2 * (max(0, self._count_bad_cards() - 2))
        )
        logging.debug(f"Determined strength of Hand for Grand game: {value}")
        return value

    def _evaluate_null(self) -> int:
        # quantifies the danger of playing a NULL game
        dangerous_suits = 0
        for suit in Card.SUITS:
            if self._evaluate_null_danger(suit):
                logging.debug(f"Cards of suit {suit} are risky for a NULL game.")
                dangerous_suits += 1
        return dangerous_suits

    def determine_reizwert(
        self, threshold: int = 8, threshold_grand: int = 12, threshold_null: int = 1
    ) -> tuple[GameType, int]:
        """
        determines how high we can go during Reizen by determine the highest valued game we would want to play
        heuristic applied:
        Jacks --> very good, suit trumps --> good, aces --> good, farben frei --> good, cards from suit without ace --> bad
        We should at least a certain strength for a game to be willing to play it.
        """
        jacks = [c for c in self.cards if c.rank == "J"]
        multiplier = determine_multiplier(jacks)

        aces = [c for c in self.cards if c.rank == "A"]
        nr_farben_frei = self._get_nr_farben_frei()

        max_reizwert = 0
        best_strength = 0
        game = GameType.PASS

        for suit in Card.SUITS:
            strength = self._evaluate_suit_game(suit, jacks, aces, nr_farben_frei)
            if strength < threshold:
                continue
            else:
                game_type = GameType(suit)
                game_value = Card.SUIT_BASE_VALUE[game_type] * multiplier
                if game_value > max_reizwert or strength >= best_strength + 2:
                    # the latter 'or' case is to allow for much stronger games to take precedence over higher valued suits
                    best_strength = strength
                    game = game_type
                    max_reizwert = game_value

        if self._evaluate_grand(jacks, aces, nr_farben_frei) >= threshold_grand:
            game_value = Card.SUIT_BASE_VALUE[GameType.GRAND] * multiplier
            if game_value > max_reizwert:
                game = GameType.GRAND
                max_reizwert = game_value

        if self._evaluate_null() <= threshold_null:
            game_value = Card.SUIT_BASE_VALUE[GameType.NULL]
            if game_value > max_reizwert:
                game = GameType.NULL
                max_reizwert = game_value

        logging.debug(
            f"Best bet for hand {self.show} is game: {game} with Reizwert: {max_reizwert}"
        )
        return game, max_reizwert

    def _druecken(self, game: GameType) -> List[Card]:
        # this function determines which cards to drop when taking the Skat, based on the game type we want to play.
        if game == GameType.PASS:
            raise NotImplementedError(
                "Somehow the person who wanted to play has suddenly decided that they can't anymore."
            )
        dropped = []
        if game == GameType.NULL:
            for _ in range(2):
                for suit in Card.SUITS:
                    if self._evaluate_null_danger(suit):
                        suit_cards = [c for c in self.cards if c.suit == suit]
                        worst = max(suit_cards, key=lambda c: c.rank_index())
                        self.cards.remove(worst)
                        dropped.append(worst)
        else:
            for _ in range(2):
                worst = self.determine_worst_card(game)
                self.cards.remove(worst)
                dropped.append(worst)

        logging.debug(f"Karten gedrückt: {dropped}")
        return dropped

    def take_skat_and_determine_game(self, skat: List[Card], bid: int):
        self.cards.extend(skat)
        game, value = self.determine_reizwert()

        if value < bid:
            logging.info(
                f"Cannot meet the bid of {bid} with any game after taking the Skat."
            )
            # TODO: This should probably just be a DEBUG statement.
            #  If this happens, the PLAYER needs to play (and maybe announce) Schneider / Schwarz spielen
            #  (or they could get rid of Jacks).
            #  Otherwise the game will be lost at the end.
            raise NotImplementedError(
                "Somehow the person who wanted to play has suddenly decided that they can't anymore."
            )
        gedrueckte_karten = self._druecken(game)

        return game, gedrueckte_karten

    def determine_worst_card(self, game: GameType) -> Card:
        # Choose the card with the lowest usefulness score
        return min(
            self.cards,
            key=lambda card: self.quantify_usefulness_of_card(
                card, game, avoid_points=False
            ),
        )

    def quantify_usefulness_of_card(
        self, card: Card, game: GameType, avoid_points: bool = True
    ) -> int:
        if game == GameType.NULL:
            raise NotImplementedError(
                "Card usefulness quantification for Null game is not implemented."
            )

        score = 100
        if card.is_trump(game):
            score += 20
        else:
            if card.rank == "A":
                score += 20  # trump aces are valued as trumps not as aces
            if card.rank != "A" and card.suit not in {
                c.suit for c in self.cards if c.rank == "A"
            }:
                score -= 20  # no ace in that suit, bad card

        if card.rank == "J":
            score += 8  # jacks better than normal trumps, but I want this to be overruled by point value of 10s / aces

        if avoid_points:
            score += Card.RANK_POINT_VALUE.get(card.rank)
        else:
            score -= Card.RANK_POINT_VALUE.get(card.rank)

        return score
