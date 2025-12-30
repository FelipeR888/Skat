import unittest

from src.hand import Hand
from src.card import Card


class TestHandFunctions(unittest.TestCase):
    def test_determine_multiplier_empty_and_various(self):
        # no jacks present -> ohne = 4 -> max = 4 -> result = 5
        self.assertEqual(Hand._determine_multiplier([]), 5)

        # only Clubs J -> mit = 1 -> result = 2
        self.assertEqual(Hand._determine_multiplier([('Clubs', 'J')]), 2)

        # only Spades J -> mit = 0, ohne = 1 -> result = 2
        self.assertEqual(Hand._determine_multiplier([('Spades', 'J')]), 2)

        # Clubs + Spades -> mit = 2 -> result = 3
        self.assertEqual(Hand._determine_multiplier([('Clubs', 'J'), ('Spades', 'J')]), 3)

        # all four jacks -> mit = 4 -> result = 5
        self.assertEqual(
            Hand._determine_multiplier([
                ('Clubs', 'J'), ('Spades', 'J'), ('Hearts', 'J'), ('Diamonds', 'J')
            ]),
            5,
        )

    def test_farbe_frei_and_get_nr_farben_frei(self):
        # Hand with Clubs Ace (non-J) and Hearts Jack (J only)
        hand = Hand([Card('Clubs', 'A'), Card('Hearts', 'J')])

        # Hearts has only a Jack, so it's considered 'farbe frei' (no non-J cards)
        self.assertTrue(hand._farbe_frei('Hearts'))
        # Clubs has a non-J card
        self.assertFalse(hand._farbe_frei('Clubs'))

        # Number of suits free (no non-J cards): Spades, Hearts, Diamonds => 3
        self.assertEqual(hand._get_nr_farben_frei(), 3)

    def test_count_fehlkarten_counts_non_j_non_a(self):
        # Cards: Clubs 10, Spades 9, Hearts A, Diamonds Q
        hand = Hand([
            Card('Clubs', '10'),
            Card('Spades', '9'),
            Card('Hearts', 'A'),
            Card('Diamonds', 'Q'),
        ])

        # For suit='Hearts' we skip hearts (and A/J) -> the three other non-J/A cards count
        self.assertEqual(hand._count_fehlkarten(suit='Hearts'), 3)

        # With no suit specified, same set of non-J/A cards counted -> 3
        self.assertEqual(hand._count_fehlkarten(), 3)


if __name__ == '__main__':
    unittest.main()
