from src.deck import Deck

def test_deal_completeness():
    deck = Deck()
    deck.shuffle()
    hands, skat = deck.deal()
    deck.test_complete_deck(hands, skat)

def test_hand():
    deck = Deck()
    deck.shuffle()
    hands, _ = deck.deal()
    print("First player's hand:")
    hands[0].show()
