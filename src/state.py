import logging
from typing import List, Set

from .player_view import PlayerView
from .utilities import (
    determine_multiplier,
    determine_winning_card,
    get_valid_suit_cards,
)
from .card import Card
from .hand import Hand
from .enums import GameType
from .deck import Deck


class GameState:
    """Tracks global game state."""

    def __init__(self, dealer_index: int, num_players: int = 3):
        all_cards = set(Deck().cards)
        self.global_in_play: Set[Card] = set(all_cards)
        self.num_players = num_players
        self.players: List[PlayerView] = [
            PlayerView(i, all_cards) for i in range(num_players)
        ]
        self.dealer = self.players[dealer_index]
        self.kommt_raus = self.get_next_player(self.dealer)
        self.original_skat = None
        self.game: GameType = GameType.NOTYETSET
        self.spieler = None
        self.winning_bid = 0

    def register_deal(self, hands: List[Hand], skat: List[Card]) -> None:
        # inform each player of their own hand
        for i, hand in enumerate(hands):
            self.players[i].set_hand(hand)
        self.original_skat = skat

    def register_winning_bid(self, player_index: int, winning_bid: int) -> None:
        if player_index == -1:
            logging.info("No game will be played this round.")
            return
        self.spieler = self.players[player_index]
        self.winning_bid = winning_bid

    def register_game_announcement(
        self, game: GameType, gedrueckte_karten: List[Card], hand: Hand
    ) -> None:
        logging.info(
            f"--- Player {self.spieler.player_index + 1} announces that they will play a {game} game. ---"
        )
        logging.debug(f"Their hand now consists of: {hand}")
        self.game = game
        for player in self.players:
            player.set_game_type(game)

        for card in gedrueckte_karten:
            self.global_in_play.remove(card)

        self.spieler.take_skat(self.original_skat, gedrueckte_karten, hand)

    def observe_play(self, player_index: int, card: Card) -> None:
        # remove from card from global_in_play and inform all player views
        self.get_player_view(player_index).play(card)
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

    def verify_valid_play(self, first_card: Card, played_card: Card, player_index: int):
        player_view = self.get_player_view(player_index)
        trumpf_angespielt = first_card.is_trump(self.game)
        playable_cards = get_valid_suit_cards(
            player_view.current_hand.cards,
            first_card.suit,
            trumpf_angespielt,
            self.game,
        )
        if playable_cards and played_card not in playable_cards:
            raise ValueError(
                f"Invalid play by Player {player_index + 1}: played {played_card} but valid cards are {playable_cards}"
            )

    def evaluate_trick(
        self, first_card: Card, second_card: Card, third_card: Card
    ) -> None:
        # Determine winner of the trick and assign points
        trick_cards = [first_card, second_card, third_card]
        winning_card = determine_winning_card(self.game, trick_cards)
        winner_index = (
            self.kommt_raus.player_index + trick_cards.index(winning_card)
        ) % self.num_players
        trick_points = sum(Card.RANK_POINT_VALUE[card.rank] for card in trick_cards)
        self.add_points(winner_index, trick_points)
        logging.info(
            f"Player {winner_index + 1} wins the trick with {winning_card} and earns {trick_points} points."
        )
        self.kommt_raus = self.get_player_view(winner_index)

    def evaluate_game_result(self) -> tuple[int, int]:
        # Evaluate if the declarer has won the game
        declarer_points = self.spieler.score
        if (declarer_points >= 61) or (self.game == GameType.NULL):
            game_won = True
            logging.info(
                f"Declarer Player {self.spieler.player_index + 1} wins the {self.game} game with {declarer_points} scored points!"
            )
        else:
            game_won = False
            logging.info(
                f"Declarer Player {self.spieler.player_index + 1} loses the {self.game} game with only {declarer_points} scored points."
            )

        if self.game == GameType.NULL:
            jack_multiplier = 1
        else:
            jack_multiplier = determine_multiplier(
                [c for c in self.spieler.original_hand if c.rank == "J"]
            )
            if declarer_points >= 90:
                jack_multiplier += 1  # Schneider
            if declarer_points == 120:
                jack_multiplier += 1  # Schwarz
        game_value = Card.SUIT_BASE_VALUE[self.game] * jack_multiplier

        if game_value >= self.winning_bid and game_won:
            score = game_value
            logging.info(
                f"Declaring Player {self.spieler.player_index + 1} earns {score} points for their win."
            )
        elif game_value < self.winning_bid:
            score = -self.winning_bid * 2
            logging.info(
                f"Declaring Player {self.spieler.player_index + 1} failed to meet their bid of {score} with a game value of only {game_value} and loses {self.winning_bid * 2} points."
            )
        else:
            score = -game_value * 2
            logging.info(
                f"Declaring Player {self.spieler.player_index + 1} loses {score} points."
            )

        return self.spieler.player_index, score
