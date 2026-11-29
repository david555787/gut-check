"""Exact win, tie, and loss counts against one random Hold'em opponent."""

from itertools import combinations

from backend.evaluator import RANKS, SUITS, evaluate


DECK = tuple(rank + suit for rank in RANKS for suit in SUITS)


def exact_equity(hole, board):
    """Count (wins, ties, losses) for a turn or river position.

    Each legal opponent hand and, on the turn, each legal river card counts
    once. The caller can convert these integer counts to probabilities later.
    """
    try:
        hole = tuple(hole)
        board = tuple(board)
    except TypeError as exc:
        raise ValueError("hole and board must be card sequences") from exc

    if len(hole) != 2 or len(board) not in (4, 5):
        raise ValueError("expected two hole cards and four or five board cards")

    known = hole + board
    if any(not isinstance(card, str) or card not in DECK for card in known):
        raise ValueError("invalid card")
    known_set = set(known)
    if len(known_set) != len(known):
        raise ValueError("duplicate card")

    remaining = tuple(card for card in DECK if card not in known_set)
    runouts = (
        ((None, board),)
        if len(board) == 5
        else tuple((river, board + (river,)) for river in remaining)
    )
    hero_scores = {river: evaluate(hole + full_board) for river, full_board in runouts}

    wins = ties = losses = 0
    for opponent in combinations(remaining, 2):
        for river, full_board in runouts:
            if river is not None and river in opponent:
                continue

            hero_score = hero_scores[river]
            opponent_score = evaluate(opponent + full_board)
            if hero_score > opponent_score:
                wins += 1
            elif hero_score == opponent_score:
                ties += 1
            else:
                losses += 1

    return wins, ties, losses
