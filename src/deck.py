from typing import List

class Card:
    SUITS = ['Clubs', 'Spades', 'Hearts', 'Diamonds']
    RANKS = ['7', '8', '9', '10', 'J', 'Q', 'K', 'A']

    SUITE_BASE_VALUE = {'Clubs': 12, 'Spades': 11, 'Hearts': 10, 'Diamonds': 9, 'Grand': 24, 'Null': 23}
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
        for jack in Card.JACK_ORDER:
            if jack in jacks:
                mit += 1
            else: 
                break

        for jack in Card.JACK_ORDER:
            if jack not in jacks:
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
        return 2 * len(jacks) + len(suit_trumps) + len(aces) + nr_farben_frei - (max(0, self._count_fehlkarten(suit) - 2))

    def _evaluate_grand(self, jacks, aces, nr_farben_frei) -> int:
        return 3 * len(jacks) + 2 * len(aces) + nr_farben_frei - 2 * (max(0, self._count_fehlkarten() - 2))

    def _evaluate_null(self) -> int:
        dangerous_suits = 0
        for suit in Card.SUITS:
            if self._evaluate_null_danger(suit):
                dangerous_suits += 1
        return dangerous_suits

    def determine_reizwert(self, threshold: int = 5, threshold_grand: int = 8, threshold_null: int = 1) -> tuple[str, int]:
        # Idee: Stärke für jedes Spiel quantifizieren
        # Buben -> gut, Asse -> gut, Farben frei -> gut, Fehlkarten -> schlecht, aber man kann 2 drücken
        # Stärke muss mindestens einen gewissen Wert erreichen
        jacks = [(c.suit, c.rank) for c in self.cards if c.rank == 'J']
        multiplier = Hand._determine_multiplier(jacks)

        aces = [(c.suit, c.rank) for c in self.cards if c.rank == 'A']
        nr_farben_frei = self._get_nr_farben_frei()
        
        max_reizwert = 0
        game = 'Pass'

        for suit in ['Clubs', 'Spades', 'Hearts', 'Diamonds']:
            if self._evaluate_suit_game(suit, jacks, aces, nr_farben_frei) < threshold:
                continue
            else:
                game_type = suit
                game_value = Card.SUITE_BASE_VALUE[suit] * multiplier
                if game_value > max_reizwert:
                    game = game_type
                    max_reizwert = game_value

        if self._evaluate_grand(jacks, aces, nr_farben_frei) >= threshold_grand:
            game_value = Card.SUITE_BASE_VALUE['Grand'] * multiplier
            if game_value > max_reizwert:
                game = 'Grand'
                max_reizwert = game_value


        if self._evaluate_null() <= threshold_null:
            game_value = Card.SUITE_BASE_VALUE['Null']
            if game_value > max_reizwert:
                game = 'Null'
                max_reizwert = game_value

        return game, max_reizwert


class Deck:
    def __init__(self):
        self.cards = [Card(suit, rank) for suit in Card.SUITS for rank in Card.RANKS]

    def shuffle(self):
        import random
        random.shuffle(self.cards)

    def deal(self, num_players=3, cards_per_player=10, skat_size=2):
        if num_players * cards_per_player + skat_size != len(self.cards):
            raise ValueError("Incorrect deal configuration for Skat deck.")
        hands = [Hand(self.cards[i*cards_per_player:(i+1)*cards_per_player]) for i in range(num_players)]
        skat = self.cards[-skat_size:]
        return hands, skat
    
    def test_complete_deck(self, hands: List[Hand], skat: List[Card]):
            all_cards = []
            for hand in hands:
                all_cards.extend(hand.cards)
            all_cards.extend(skat)
            assert len(all_cards) == 32, f"Expected 32 cards, got {len(all_cards)}"
            card_set = {(card.suit, card.rank) for card in all_cards}
            assert len(card_set) == 32, f"Expected 32 unique cards, got {len(card_set)}"
            print("Test passed: All 32 cards are present and unique.")
