# Skat

Python implementation of the Skat card game. 
Run main to see a full game with justifications why each action has been taken / card has been played.
Set logging level to 'INFO' to only see what an observer would see. 

## Prerequisites

- Python 3.10 or newer
- pip (packaged with recent Python releases)
- Recommended: a virtual environment (venv)
- Supported platforms: Windows, macOS, Linux

## Running

- To run an example game execute:
  - `python main.py`
  - this includes a full game with justifications why each action has been taken / card has been played.
  - To only see what an observer would see, set logging level to 'INFO' in `main.py` (default is 'DEBUG').
- Run the test suite:
  - `python run_tests.py`
  - or `python -m unittest`

## Contents

- [src/](src/) — package source
- [test/](test/) — unit tests
- [.github/workflows/python-build.yml](.github/workflows/python-build.yml) — CI that builds a distribution and runs tests

## Source file overview

- [src/card.py](src/card.py): `Card` representation, suits/ranks and comparison helpers.
- [src/deck.py](src/deck.py): `Deck` representation, creation, shuffling and dealing functionality.
- [src/game.py](src/game.py): high-level game flow, orchestration of the bidding and the games rounds, scoring.
- [src/hand.py](src/hand.py): list of Cards, methods that only use the information inside itself, e.g. determining how high a hand can go during bidding (as opposed to player_view methods).
- [src/state.py](src/state.py): game state data (players, tricks, current turn) and state transitions.
- [src/player_view.py](src/player_view.py): each players view of the game state. Contains all methods in which knowledge about more than just the own Cards is required, e.g. all the functions to determine which card to play.

## Overview of game execution

1. Creates a Deck out of all Cards
2. Shuffles and Deals to create 3 separate Hands and the Skat and initializes the game state (including the 3 Player Views)
3. Each Hand determines their highest possible bid and according to the Skat bidding logic, the `Reizen` is executed until only one Hand is left.
4. This Hands Player is set as the `Spieler`, takes the Skat, determines which game they want to play, and puts 2 Cards away (`Drücken`)
5. 10 Rounds (i.e. all 30 Cards) are played in which each Player plays the legal card in their best interest according to their Player View. After each round the Winner of the Trick is determined and the state updated accordingly. 
6. Finally, the winner of the game is announced and scored.

## Supported Python versions

- This project requires Python >= 3.10 (uses PEP 604 unions and modern typing features).

## Contributing

Contributions are welcome. Suggested workflow:

1. Fork the repository and create a feature branch.
2. Add tests for new behavior or bug fixes.
3. Run the test suite locally and ensure all tests pass.
4. Open a pull request with a clear description of changes.

