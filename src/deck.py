from typing import List


class Card:
    SUITS = ['Clubs', 'Spades', 'Hearts', 'Diamonds']
    RANKS = ['7', '8', '9', '10', 'J', 'Q', 'K', 'A']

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
    
    def reizen(self) -> int:
        pass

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
            card_set = set((card.suit, card.rank) for card in all_cards)
            assert len(card_set) == 32, f"Expected 32 unique cards, got {len(card_set)}"
            print("Test passed: All 32 cards are present and unique.")
