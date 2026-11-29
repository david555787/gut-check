from backend.enumerate import exact_equity
from backend.montecarlo import simulate
from backend.stats import equity_from_counts, standard_error


def compute_equity(hole, board, n=20000, seed=None):
    """Pick exact enumeration or Monte Carlo based on the street."""
    if len(board) in (1, 2):
        raise ValueError("board must have 0, 3, 4 or 5 cards")

    if len(board) >= 4:
        wins, ties, losses = exact_equity(hole, board)
        method = "exact"
    else:
        wins, ties, losses = simulate(hole, board, n, seed)
        method = "monte_carlo"

    total = wins + ties + losses
    equity = equity_from_counts(wins, ties, losses)
    std_error = 0.0 if method == "exact" else standard_error(equity, total)

    return {
        "wins": wins,
        "ties": ties,
        "losses": losses,
        "total": total,
        "equity": equity,
        "method": method,
        "std_error": std_error,
    }