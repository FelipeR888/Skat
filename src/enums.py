from enum import Enum


class GameType(Enum):
    GRAND = "Grand"
    NULL = "Null"
    CLUBS = "Clubs"
    SPADES = "Spades"
    HEARTS = "Hearts"
    DIAMONDS = "Diamonds"
    PASS = "Pass"
    SURRENDER = "Surrender"
    NOTYETSET = "Notyetset"


REIZEN_VALUES = [
    18,
    20,
    22,
    23,
    24,
    27,
    30,
    33,
    35,
    36,
    40,
    44,
    46,
    48,
    50,
    55,
    59,
    60,
    72,
    96,
    120,
    144,
    168,
    192,
    216,
    240,
]
