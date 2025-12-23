from src.deck import Card, Hand

# Hand 1: Grand mit 3. -> 96
hand1 = Hand([
    Card('Clubs', 'J'), Card('Spades', 'J'), Card('Hearts', 'J'),
    Card('Diamonds', 'A'), Card('Diamonds', 'K'), Card('Diamonds', 'Q'),
    Card('Clubs', 'A'), Card('Spades', 'A'), Card('Hearts', 'A'), Card('Clubs', '10')
])
hand1_expected_value = 96 #TODO Schneider Ansagen

# Hand 2: ziemlich sicheres Herz Spiel, bis 40 Punkte in Farben abgegeben, 10-20 in Trumpfstichen
# ohne zwei, spiel 3 -> 30
hand2 = Hand([
    Card('Hearts', 'A'), Card('Hearts', 'K'), Card('Hearts', 'Q'), Card('Hearts', 'J'),
    Card('Hearts', '10'), Card('Hearts', '9'), Card('Hearts', '8'), Card('Clubs', 'A'),
    Card('Clubs', '7'), Card('Spades', '7')
])
hand2_expected_value = 30

# Hand 3: gutes Blatt, Kreuz / Pik beides ok --> Kreuz ohne 2 ist max. Reizwert -> 36
hand3 = Hand([
    Card('Hearts', 'J'), Card('Diamonds', 'J'), Card('Clubs', 'A'), Card('Clubs', '10'),
    Card('Clubs', 'K'), Card('Spades', 'A'), Card('Spades', '10'), Card('Spades', 'K'),
    Card('Hearts', '10'), Card('Hearts', '8')
])
hand3_expected_value = 36

# Hand 4: sicheres Null Spiel. -> 23 
hand4 = Hand([
    Card('Clubs', '7'), Card('Clubs', '8'), Card('Spades', '7'), Card('Spades', '8'),
    Card('Hearts', '7'), Card('Hearts', '8'), Card('Diamonds', '7'), Card('Diamonds', '8'),
    Card('Clubs', '9'), Card('Spades', '9')
])
hand4_expected_value = 23 #TODO Null Hand / Ouvert?

# Hand 5: müll, nicht Spieler -> 0
hand5 = Hand([
    Card('Clubs', '7'), Card('Clubs', '8'), Card('Clubs', '10'), Card('Spades', '9'),
    Card('Spades', '10'), Card('Hearts', 'Q'), Card('Hearts', 'K'), Card('Hearts', 'J'),
    Card('Diamonds', '7'), Card('Diamonds', '10')
])
hand5_expected_value = 0

def test_reizen_expected_values():
    assert hand1.reizen() == hand1_expected_value, f"Hand 1 expected {hand1_expected_value}, got {hand1.reizen()}"
    assert hand2.reizen() == hand2_expected_value, f"Hand 2 expected {hand2_expected_value}, got {hand2.reizen()}"
    assert hand3.reizen() == hand3_expected_value, f"Hand 3 expected {hand3_expected_value}, got {hand3.reizen()}"
    assert hand4.reizen() == hand4_expected_value, f"Hand 4 expected {hand4_expected_value}, got {hand4.reizen()}"
    assert hand5.reizen() == hand5_expected_value, f"Hand 5 expected {hand5_expected_value}, got {hand5.reizen()}"


# Note: tests are executed via the test runner (run_tests.py / unittest).