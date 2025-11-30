
from src.deck import Card, Hand, Deck

valid_hand_1 = Hand([Card('Clubs', '7'), Card('Clubs', '8'), Card('Clubs', '9'), Card('Clubs', '10'),
                Card('Clubs', 'J'), Card('Clubs', 'Q'), Card('Clubs', 'K'), Card('Clubs', 'A'),
                Card('Spades', '7'), Card('Spades', '8')])

valid_hand_2 = Hand([Card('Spades', '9'), Card('Spades', '10'), Card('Spades', 'J'), Card('Spades', 'Q'),
                Card('Spades', 'K'), Card('Spades', 'A'), Card('Hearts', '7'), Card('Hearts', '8'),
                Card('Hearts', '9'), Card('Hearts', '10')])

valid_hand_3 = Hand([Card('Hearts', 'J'), Card('Hearts', 'Q'), Card('Hearts', 'K'), Card('Hearts', 'A'),
                Card('Diamonds', '7'), Card('Diamonds', '8'), Card('Diamonds', '9'), Card('Diamonds', '10'),
                Card('Diamonds', 'J'), Card('Diamonds', 'Q')])

valid_skat = [Card('Diamonds', 'K'), Card('Diamonds', 'A')]

invalid_hand_1 = Hand([Card('Hearts', 'J'), Card('Hearts', 'Q'), Card('Hearts', 'K'), Card('Hearts', 'A'),
                Card('Diamonds', '7'), Card('Diamonds', '8'), Card('Diamonds', '9'), Card('Diamonds', '10'),
                Card('Diamonds', 'J')]) # Only 9 cards

invalid_skat_1 = [Card('Diamonds', 'J'), Card('Diamonds', 'A')]

def test_complete_deck_cases():
    deck = Deck()
    # Valid case: should not raise
    try:
        deck.test_complete_deck([valid_hand_1, valid_hand_2, valid_hand_3], valid_skat)
        print("Valid hands and skat: PASSED")
    except AssertionError as e:
        print(f"Valid hands and skat: FAILED ({e})")

    # Invalid hand: should raise AssertionError
    try:
        deck.test_complete_deck([valid_hand_1, valid_hand_2, invalid_hand_1], valid_skat)
        print("Invalid hand: FAILED (no error raised)")
    except AssertionError:
        print("Invalid hand: PASSED (error raised)")

    # Invalid skat: should raise AssertionError
    try:
        deck.test_complete_deck([valid_hand_1, valid_hand_2, valid_hand_3], invalid_skat_1)
        print("Invalid skat: FAILED (no error raised)")
    except AssertionError:
        print("Invalid skat: PASSED (error raised)")


