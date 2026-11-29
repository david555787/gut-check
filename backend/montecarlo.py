"""Monte Carlo win, tie, and loss counts against one random opponent."""

import random

from backend.enumerate import DECK
from backend.evaluator import evaluate


def _prepare_cards(hole, board):
    try:
        hero = tuple(hole)
        community = tuple(board)
    except TypeError as exc:
        raise ValueError("hole and board must be card sequences") from exc

    if len(hero) != 2 or len(community) > 5:
        raise ValueError("expected two hole cards and at most five board cards")

    known = hero + community
    if not all(isinstance(card, str) and card in DECK for card in known):
        raise ValueError("invalid card")
    known_cards = set(known)
    if len(known_cards) != len(known):
        raise ValueError("duplicate card")

    remaining = tuple(card for card in DECK if card not in known_cards)
    return hero, community, remaining


def simulate(hole, board, n, seed=None):
    """Sample an opponent hand and missing board cards without replacement per trial."""
    if isinstance(n, bool) or not isinstance(n, int) or n <= 0:
        raise ValueError("n must be a positive integer")

    hero, community, remaining = _prepare_cards(hole, board)
    rng = random.Random(seed)
    cards_per_trial = 2 + 5 - len(community)
    wins = ties = losses = 0

    for _ in range(n):
        drawn = rng.sample(remaining, cards_per_trial)
        opponent = tuple(drawn[:2])
        full_board = community + tuple(drawn[2:])
        hero_score = evaluate(hero + full_board)
        opponent_score = evaluate(opponent + full_board)

        if hero_score > opponent_score:
            wins += 1
        elif hero_score == opponent_score:
            ties += 1
        else:
            losses += 1

    return wins, ties, losses
