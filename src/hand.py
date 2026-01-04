import logging
from typing import List

from .utilities import determine_multiplier
from .enums import GameType
from .card import Card

class Hand:
    def __init__(self, cards):
        self.cards = list(cards)

    def show(self):
        # Order by suit, then rank
        ordered = sorted(self.cards, key=lambda c: (c.suit_index(), c.rank_index()))
        for card in ordered:
            print(card)

    def __repr__(self):
        ordered = sorted(self.cards, key=lambda c: (c.suit_index(), c.rank_index()))
        return ', '.join(str(card) for card in ordered)

    @staticmethod
    def _determine_multiplier(jacks: List[Card]) -> int:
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

    def _farbe_frei(self, suit: str) -> bool:
        for card in self.cards:
            if card.suit == suit and card.rank != 'J':
                return False
        return True

    def _get_nr_farben_frei(self) -> int:
        count = 0
        for suit in Card.SUITS:
            if self._farbe_frei(suit):
                count += 1
        return count

    def _count_fehlkarten(self, suit: str = None) -> int:
        # nicht-Trümpfe ohne zugehöriges Ass auf der Hand
        count = 0
        for card in self.cards:
            if card.rank in ('J', 'A') or card.suit == suit:
                continue
            elif Card(card.suit, 'A') not in self.cards:
                count += 1
        return count

    def _evaluate_null_danger(self, suit) -> bool:
        # Sieben Neun Bauer steht wie eine Mauer
        suit_cards = [c.rank for c in self.cards if c.suit == suit]
        if len(suit_cards) == 0:
            return False
        elif '7' not in suit_cards:
            return True
        elif '8' not in suit_cards and '9' not in suit_cards and len(suit_cards) > 1:
            return True
        elif '10' in suit_cards or 'J' in suit_cards or ('8' in suit_cards and '9' in suit_cards) or len(suit_cards) <= 2:
            return False
        return True

    def _evaluate_suit_game(self, suit, jacks, aces, nr_farben_frei) -> int:
        suit_trumps = [c for c in self.cards if c.suit == suit and c.rank != 'J']
        # Jacks --> very good, suit trumps --> good, aces --> good, farben frei --> good, fehlkarten --> bad, aber man kann 2 drücken
        value = 2 * len(jacks) + len(suit_trumps) + len(aces) + nr_farben_frei - (max(0, self._count_fehlkarten(suit) - 2))
        logging.debug(f"Determined strength of Hand for suit game {suit}: {value}")
        return value
    
    def _evaluate_grand(self, jacks, aces, nr_farben_frei) -> int:
        # Jacks --> very good, aces --> good, farben frei --> good, fehlkarten --> very bad, aber man kann 2 drücken
        value = 3 * len(jacks) + 2 * len(aces) + nr_farben_frei - 2 * (max(0, self._count_fehlkarten() - 2))
        logging.debug(f"Determined strength of Hand for Grand game: {value}")
        return value
    def _evaluate_null(self) -> int:
        dangerous_suits = 0
        for suit in Card.SUITS:
            if self._evaluate_null_danger(suit):
                dangerous_suits += 1
        return dangerous_suits

    def determine_reizwert(self, threshold: int = 10, threshold_grand: int = 12, threshold_null: int = 1) -> tuple[GameType, int]:
        # Idee: Stärke für jedes Spiel quantifizieren
        # Buben -> gut, Asse -> gut, Farben frei -> gut, Fehlkarten -> schlecht, aber man kann 2 drücken
        # Stärke muss mindestens einen gewissen Wert erreichen
        jacks = [c for c in self.cards if c.rank == 'J']
        multiplier = determine_multiplier(jacks)

        aces = [c for c in self.cards if c.rank == 'A']
        nr_farben_frei = self._get_nr_farben_frei()

        max_reizwert = 0
        game = GameType.PASS

        for suit in Card.SUITS:
            if self._evaluate_suit_game(suit, jacks, aces, nr_farben_frei) < threshold:
                continue
            else:
                game_type = GameType(suit)
                game_value = Card.SUITE_BASE_VALUE[game_type] * multiplier
                if game_value > max_reizwert:
                    game = game_type
                    max_reizwert = game_value

        if self._evaluate_grand(jacks, aces, nr_farben_frei) >= threshold_grand:
            game_value = Card.SUITE_BASE_VALUE[GameType.GRAND] * multiplier
            if game_value > max_reizwert:
                game = GameType.GRAND
                max_reizwert = game_value


        if self._evaluate_null() <= threshold_null:
            game_value = Card.SUITE_BASE_VALUE[GameType.NULL]
            if game_value > max_reizwert:
                game = GameType.NULL
                max_reizwert = game_value

        logging.debug(f"Best bet for hand {self.show} is game: {game} with Reizwert: {max_reizwert}")
        return game, max_reizwert
    
    def _druecken(self, game) -> List[Card]:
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
            logging.info(f"Cannot meet the bid of {bid} with any game after taking the Skat.")
            return GameType.SURRENDER
            #TODO: Eigentlich sollte das wohl nur ein Debug statement sein und Spieler MUSS dann Schneider / Schwarz spielen bzw. sogar ansagen
        gedrueckte_karten = self._druecken(game)

        return game, gedrueckte_karten

    def determine_worst_card(self, game: GameType) -> Card:
        # Choose the card with the lowest usefulness score
        return min(self.cards, key=lambda card: self._quantify_usefulness_of_card(card, game, want_points = False))

    def _quantify_usefulness_of_card(self, card: Card, game: GameType, want_points: bool = True) -> int:
        if game == GameType.NULL:
            raise NotImplementedError("Card usefulness quantification for Null game is not implemented.")

        score = 100
        if card.is_trump(game):
            score += 20
        
        if card.rank == 'J':
            score += 8 #jacks better than normal trumps but i want this to be overruled by point value of 10s / aces

        if card.rank == 'A' and not card.is_trump(game):
            score += 20 #trump aces are valued as trumps not as aces

        if card.rank != 'A' and card.suit not in {c.suit for c in self.cards if c.rank == 'A'}:
            score -= 20 #no ace in that suit, bad card

        if want_points:
            score += Card.RANK_POINT_VALUE.get(card.rank)
        else:
            score -= Card.RANK_POINT_VALUE.get(card.rank)

        return score