import logging
from typing import List, Set

from .utilities import get_trump_suit_from_game, get_valid_suit_cards, determine_winning_card

from .card import Card
from .hand import Hand
from .enums import GameType
from .deck import Deck


class PlayerView:
    """Represents a single player's perspective: which cards they know about and their score."""

    def __init__(self, player_index: int, all_cards: Set[Card]):
        self.player_index = player_index
        self.game_type: GameType = GameType.NOTYETSET
        self.current_hand: Hand | None = None
        self.original_hand: Hand | None = None
        # Cards that are still in play (not yet played) from this player's perspective
        # initialized to all cards
        self.unknown_cards: Set[Card] = set(all_cards)
        self.score: int = 0
        self.ist_spieler: bool = False

    def set_hand(self, hand: Hand) -> None:
        for card in hand.cards: self.unknown_cards.discard(card)
        self.current_hand = hand
        self.original_hand = list(hand.cards)

    def set_game_type(self, game_type: GameType) -> None:
        self.game_type = game_type

    def take_skat(self, original_skat: List[Card], gedrueckte_karten: List[Card], hand: Hand) -> None:
        for card in original_skat:
            self.unknown_cards.remove(card)
        self.add_points(sum(Card.RANK_POINT_VALUE[card.rank] for card in gedrueckte_karten))
        # Die Hand nach dem Drücken ist die für die Wertung am Ende entscheidende
        self.current_hand = hand
        self.original_hand = list(hand.cards)
        self.ist_spieler = True

    def observe_play(self, card: Card) -> None:
        self.unknown_cards.discard(card)

    def remove_from_play(self, card: Card) -> None:
        self.unknown_cards.discard(card)

    def add_points(self, points: int) -> None:
        self.score += points

    def get_playable_card_anspielen(self) -> Card:
        if not self.current_hand.cards:
            raise ValueError("No cards left in hand to play.")

        trump_suit = get_trump_suit_from_game(self.game_type)
        if self.ist_spieler:
            # While the non-players have trumps, the player wants to draw them out
            trumpf_draussen = [card for card in self.unknown_cards if card.is_trump(self.game_type)]
            if trumpf_draussen:
                logging.debug(f"Player {self.player_index + 1} knows that trumps are still out there: {trumpf_draussen}. Since they are the Spieler, they will try to draw them out.")
                play_trump = self._anspiel_trumpf_ziehen(trump_suit)
                if play_trump:
                    return play_trump
            else:
                logging.debug(f"Player {self.player_index + 1} knows that no trumps are left.")

        for suit in Card.SUITS:
            if suit == trump_suit:
                continue
            highest_suit_card = self._have_highest_card_in_suit(suit)
            if highest_suit_card:
                logging.debug(f"Player {self.player_index + 1} has the highest remaining card in suit {suit} and will lead it.")
                return highest_suit_card

        logging.debug(f"Player {self.player_index + 1} does not have the highest card in any non-trump suit. They will play their safest card.")
        return min(self.current_hand.cards, key=lambda card: self.current_hand.quantify_usefulness_of_card(card, self.game_type, want_points = False))

    def _anspiel_trumpf_ziehen(self, trump_suit) -> Card | None:
        trumps_in_hand = [card for card in self.current_hand.cards if card.is_trump(self.game_type)]
        if not trumps_in_hand:
            return None

        highest_card = self._have_highest_card_in_suit(trump_suit, is_trump=True)
        if highest_card:
            logging.debug(f"Player {self.player_index + 1} has the highest remaining trump and will lead it to draw out other trumps.")
            return highest_card
        else:
            # play the lowest trump to try to draw out others but not 10 / Ace
            return min(trumps_in_hand, key=lambda card: self.current_hand.quantify_usefulness_of_card(card, self.game_type, want_points = False))

    def get_playable_card_zugeben(self, first_card: Card, is_last: bool, second_card: Card = None, spieler_was_first: bool = False) -> Card:
        if (is_last and not second_card) or (not is_last and second_card):
            raise ValueError(f"A second card must exists iff player is last but is_last is {is_last}.")
        trumpf_angespielt = first_card.is_trump(self.game_type)
        muss_zugeben = True
        playable_cards = get_valid_suit_cards(self.current_hand.cards, first_card.suit, trumpf_angespielt, self.game_type)
        if not playable_cards:
            muss_zugeben = False #no card of the first cards color --> can play any card
            playable_cards = self.current_hand.cards
        highest_card = self._have_highest_card_in_suit(first_card.suit, is_trump=trumpf_angespielt)
        if self.ist_spieler:
            if highest_card:
                return highest_card
            elif not muss_zugeben and not trumpf_angespielt:
                if is_last:
                    points_played = Card.RANK_POINT_VALUE[first_card] + Card.RANK_POINT_VALUE[second_card]
                    if points_played > 6: #Try to win the trick by
                        return self._stechen()
                    else: #Abspatzen
                        return self._get_useless_card_to_play(playable_cards, want_points = False)
                else:
                    return self._stechen()
            else: #Cant win the trick, play worst card
                return self._get_useless_card_to_play(playable_cards, want_points = False)
        else:
            if highest_card and not trumpf_angespielt:
                return highest_card
            elif spieler_was_first :
                if is_last:
                    if determine_winning_card(self.game_type, [first_card, second_card]) == first_card:
                        return self._stechen()
                    else:
                        #Schmieren
                        return self._get_useless_card_to_play(playable_cards, want_points = True)
                else:
                    return self._stechen()
            elif is_last:
                if determine_winning_card(self.game_type, [first_card, second_card]) == first_card:
                    #Schmieren
                    return self._get_useless_card_to_play(playable_cards, want_points = True)
                else:
                    #Abschmeissen
                    return self._get_useless_card_to_play(playable_cards, want_points = False)
            elif self._higher_card_unknown(first_card):
                #Spieler is last and will probably get the trick, no points
                return self._get_useless_card_to_play(playable_cards, want_points=False)
            else:
                return self._get_useless_card_to_play(playable_cards, want_points=True)

    def _get_useless_card_to_play(self, playable_cards: List[Card], want_points: bool) -> Card:
        return min(playable_cards,
                   key=lambda card: self.original_hand.quantify_usefulness_of_card(
                       card, self.game_type, want_points=want_points))

    def _higher_card_unknown(self, first_card: Card) -> bool:
        for card in self.unknown_cards:
            if determine_winning_card(self.game_type, [first_card, card]) != first_card:
                return True
        return False

    def _have_highest_card_in_suit(self, suit: str, is_trump: bool = False) -> Card | None:
        # Check if there are any unknown cards in the same suit with higher rank, if not return the highest card
        cards = get_valid_suit_cards(self.current_hand.cards, suit, is_trump, self.game_type)
        if not cards:
            return None

        if is_trump and 'J' in [card.rank for card in cards]:
            highest_card = min([card for card in cards if card.rank == 'J'], key=lambda c: c.suit_index())
        else:
            highest_card = max(cards, key=lambda c: c.rank_index())

        for unknown_card in self.unknown_cards:
            if is_trump and unknown_card.rank == 'J':
                if unknown_card.suit_index() > highest_card.suit_index():
                    return None
            if unknown_card.suit == suit and unknown_card.rank_index() > highest_card.rank_index():
                return None

        return highest_card

    def _stechen(self) -> Card:
        pass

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

    def register_game_announcement(self, game: GameType, gedrueckte_karten: List[Card], hand: Hand) -> None:
        self.game = game
        for player in self.players:
            player.set_game_type(game)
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
    
    def evaluate_trick(self, first_card: Card, second_card: Card, third_card: Card) -> None:
        # Determine winner of the trick and assign points
        trick_cards = [first_card, second_card, third_card]
        winning_card = determine_winning_card(self.game, trick_cards)
        winner_index = (self.kommt_raus.player_index + trick_cards.index(winning_card)) % self.num_players
        trick_points = sum(Card.RANK_POINT_VALUE[card.rank] for card in trick_cards)
        self.add_points(winner_index, trick_points)
        logging.info(f"Player {winner_index + 1} wins the trick with {winning_card} and earns {trick_points} points.")
        self.kommt_raus = self.get_player_view(winner_index)
