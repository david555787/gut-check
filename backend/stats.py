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

def _check_nonempty(guesses):
    if not guesses:
        raise ValueError("need at least one guess")


def mean_signed_error(guesses):
    """Average of (guess - true equity). Positive means overestimating."""
    _check_nonempty(guesses)
    return sum(g["guess"] - g["true_equity"] for g in guesses) / len(guesses)


def mean_abs_error(guesses):
    """Average size of the miss, ignoring direction."""
    _check_nonempty(guesses)
    return sum(abs(g["guess"] - g["true_equity"]) for g in guesses) / len(guesses)


def mean_squared_error(guesses):
    """Average squared miss. Big misses count much more than small ones."""
    _check_nonempty(guesses)
    return sum((g["guess"] - g["true_equity"]) ** 2 for g in guesses) / len(guesses)


def calibration_bins(guesses, n_bins=5, min_count=5):
    """Group guesses by how confident the guess was, then compare each group's
    average guess with its average true equity."""
    groups = [[] for _ in range(n_bins)]
    for g in guesses:
        index = min(int(g["guess"] * n_bins), n_bins - 1)
        groups[index].append(g)

    bins = []
    for i, items in enumerate(groups):
        count = len(items)
        bins.append({
            "low": i / n_bins,
            "high": (i + 1) / n_bins,
            "count": count,
            "mean_guess": sum(g["guess"] for g in items) / count if count else None,
            "mean_true": sum(g["true_equity"] for g in items) / count if count else None,
            "enough": count >= min_count,
        })
    return bins


def by_street(guesses):
    """Count and average errors separately for preflop, flop, turn and river."""
    groups = {}
    for g in guesses:
        groups.setdefault(g["street"], []).append(g)
    return {
        street: {
            "count": len(items),
            "mean_signed_error": mean_signed_error(items),
            "mean_abs_error": mean_abs_error(items),
        }
        for street, items in groups.items()
    }