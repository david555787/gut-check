import math


def equity_from_counts(wins, ties, losses):
    """Equity = (wins + ties / 2) / total. Ties count as half a win."""
    total = wins + ties + losses
    if total == 0:
        raise ValueError("need at least one simulated hand")
    return (wins + ties / 2) / total


def standard_error(p, n):
    """Standard error of a Monte Carlo estimate: sqrt(p * (1 - p) / n)."""
    return math.sqrt(p * (1 - p) / n)