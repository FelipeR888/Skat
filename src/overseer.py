import random
from .game import Game

class Overseer:
    #TODO obsolete with state class
    def __init__(self, seed: int | None = None):
        self.player_1_score = 0
        self.player_2_score = 0
        self.player_3_score = 0

        self.current_round = 1
        self.dealer = 0
        
        if self.seed is not None:
            random.seed(self.seed)

    def rotate_dealer(self):
        self.dealer = (self.dealer + 1) % 3

    def start_round(self):
        print(f"--- Starting Round {self.current_round} ---")
        print(f"Dealer is Player {self.dealer + 1}")
        print(f"Player {(self.dealer + 1) % 3 + 1} is first to play.")
        print(f"Player {(self.dealer + 1) % 3 + 2} will start Reizen.")

        game = Game(dealer=self.dealer)
        

        self.current_round += 1
        self.dealer = self.rotate_dealer()