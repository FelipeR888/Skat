import logging
from typing import List, Set

from .card import Card

from .hand import Hand
from .enums import GameType
from .deck import Deck


class PlayerView:
    """Represents a single player's perspective: which cards they know about and their score."""

    def __init__(self, player_index: int, all_cards: Set[Card]):
        self.player_index = player_index
        self.current_hand: Hand | None = None
        self.original_hand: Hand | None = None
        # Cards that are still in play (not yet played) from this player's perspective
        # initialized to all cards
        self.unknown_cards: Set[Card] = set(all_cards)
        self.score: int = 0

    def set_hand(self, hand: Hand) -> None:
        for card in hand.cards: self.unknown_cards.discard(card)
        self.current_hand = hand
        self.original_hand = list(hand.cards)

    def take_skat(self, original_skat: List[Card], gedrueckte_karten: List[Card], hand: Hand) -> None:
        for card in original_skat: self.unknown_cards.remove(card)
        self.add_points(sum(Card.RANK_POINT_VALUE[card.rank] for card in gedrueckte_karten))
        # Die Hand nach dem Drücken ist die für die Wertung am Ende entscheidende
        self.current_hand = hand
        self.original_hand = list(hand.cards)

    def observe_play(self, card: Card) -> None:
        # When a card is played it is no longer in play
        self.unknown_cards.discard(card)

    def remove_from_play(self, card: Card) -> None:
        self.unknown_cards.discard(card)

    def add_points(self, points: int) -> None:
        self.score += points


class GameState:
    """Tracks global in-play set and per-player perspectives."""

    def __init__(self, dealer_index: int, num_players: int = 3):
        all_cards = set(Deck().cards)
        self.global_in_play: Set[Card] = set(all_cards)
        self.num_players = num_players
        self.players: List[PlayerView] = [PlayerView(i, all_cards) for i in range(num_players)]
        self.dealer = self.players[dealer_index]
        self.kommt_raus = self.get_next_player(self.dealer)
        self.original_skat = None
        self.game: GameType = GameType.NOTYETSET
        self.spieler = None
        self.winning_bid = 0

    def register_deal(self, hands: List[Hand], skat: List[Card]) -> None:
        # inform each player of their own hand; remove no cards from global_in_play — they are still in play
        for i, hand in enumerate(hands):
            self.players[i].set_hand(hand)
        self.original_skat = skat

    def register_winning_bid(self, player_index: int, winning_bid: int) -> None:
        if player_index == -1:
            logging.info("No game will be played this round.")
            return
        self.spieler = self.players[player_index]
        self.winning_bid = winning_bid

    def register_game_announcement(self, game: GameType, gedrueckte_karten: List[Card], hand: Hand) -> None:
        self.game = game
        self.spieler.take_skat(self.original_skat, gedrueckte_karten, hand)

    def observe_play(self, card: Card) -> None:
        # remove from global in play and inform all player views
        self.global_in_play.discard(card)
        for pv in self.players:
            pv.observe_play(card)

    def add_points(self, player_index: int, points: int) -> None:
        self.players[player_index].add_points(points)

    def get_player_view(self, player_index: int) -> PlayerView:
        return self.players[player_index]

    def get_next_player(self, current_player: PlayerView) -> PlayerView:
        next_index = (current_player.player_index + 1) % self.num_players
        return self.players[next_index]