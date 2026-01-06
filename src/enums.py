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
