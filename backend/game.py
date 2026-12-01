"""Deal random Hold'em spots for the calibration game."""

from backend.enumerate import DECK


BOARD_LENGTHS = {"preflop": 0, "flop": 3, "turn": 4, "river": 5}


def random_scenario(rng):
    """Choose a weighted street and deal its hole and community cards."""
    street = rng.choices(tuple(BOARD_LENGTHS), weights=(1, 2, 2, 2), k=1)[0]
    cards = rng.sample(DECK, 2 + BOARD_LENGTHS[street])
    return {"hole": cards[:2], "board": cards[2:], "street": street}


def street_for_board(board):
    """Return the Hold'em street for a valid community-card count."""
    for street, length in BOARD_LENGTHS.items():
        if len(board) == length:
            return street
    raise ValueError("board must have 0, 3, 4 or 5 cards")
