import pytest

from backend.service import compute_equity
from backend.stats import equity_from_counts, standard_error


def test_river_nuts_are_exact_and_win_every_opponent_hand():
    # Seven known cards leave 45 unseen cards and 990 opponents; the spade royal cannot lose or tie.
    result = compute_equity(["As", "Ks"], ["Qs", "Js", "Ts", "2d", "3c"])

    assert result == {
        "wins": 990,
        "ties": 0,
        "losses": 0,
        "total": 990,
        "equity": 1.0,
        "method": "exact",
        "std_error": 0.0,
    }


def test_turn_uses_exact_enumeration_for_every_opponent_and_river():
    # Six known cards leave 46 choices, giving C(46, 2) opponent hands times 44 rivers.
    result = compute_equity(["Ah", "Kh"], ["Qh", "Jd", "2c", "7s"])

    assert result["method"] == "exact"
    assert result["total"] == 45_540
    assert result["wins"] + result["ties"] + result["losses"] == 45_540
    assert result["std_error"] == 0.0


def test_preflop_uses_seeded_monte_carlo_and_reports_sampling_error():
    # Every trial has one outcome, and pocket aces can both win and lose against random hands.
    result = compute_equity(["As", "Ah"], [], n=2_000, seed=1)

    assert result["method"] == "monte_carlo"
    assert result["total"] == 2_000
    assert result["wins"] + result["ties"] + result["losses"] == 2_000
    assert 0 < result["equity"] < 1
    assert result["equity"] == equity_from_counts(
        result["wins"], result["ties"], result["losses"]
    )
    assert result["std_error"] == standard_error(result["equity"], result["total"])
    assert result["std_error"] > 0


def test_flop_uses_monte_carlo_with_requested_trial_count():
    # Three community cards form a flop, and each of the 2,000 simulations contributes one outcome.
    result = compute_equity(["As", "Ah"], ["Kd", "7c", "2h"], n=2_000, seed=1)

    assert result["method"] == "monte_carlo"
    assert result["total"] == 2_000


@pytest.mark.parametrize("board", [["Kd"], ["Kd", "7c"]], ids=["one-card", "two-card"])
def test_incomplete_board_streets_raise_value_error(board):
    # Hold'em moves from zero community cards directly to three, never one or two.
    with pytest.raises(ValueError):
        compute_equity(["As", "Ah"], board, n=10, seed=1)


def test_same_seed_repeats_preflop_result():
    # The Monte Carlo sampler uses the same random sequence for identical seed and inputs.
    first = compute_equity(["As", "Ah"], [], n=2_000, seed=1)
    second = compute_equity(["As", "Ah"], [], n=2_000, seed=1)

    assert first == second


@pytest.mark.parametrize(
    ("hole", "board", "n"),
    [
        (["Ax", "Ah"], [], 10),
        (["As", "Ah"], ["As", "Kd", "7c"], 10),
        (["As", "Ah"], [], 0),
    ],
    ids=["invalid-card", "duplicate-card", "bad-n"],
)
def test_invalid_cards_duplicates_and_bad_n_raise_value_error(hole, board, n):
    # The called enumerator or sampler rejects invalid cards, duplicate cards, and nonpositive trials.
    with pytest.raises(ValueError):
        compute_equity(hole, board, n=n, seed=1)
