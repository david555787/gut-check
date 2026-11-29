import pytest

import backend.montecarlo as montecarlo
from backend.enumerate import exact_equity
from backend.stats import equity_from_counts, standard_error


@pytest.mark.parametrize(
    "board",
    [
        [],
        "Qh 7c 2s".split(),
        "Qh 7c 2s 9d".split(),
        "Qh 7c 2s 9d 4h".split(),
    ],
    ids=["preflop", "flop", "turn", "river"],
)
def test_counts_sum_to_n_at_every_street(board):
    # Every simulation has exactly one outcome: a win, tie, or loss.
    n = 100
    counts = montecarlo.simulate("As Kh".split(), board, n, seed=11)
    assert sum(counts) == n


def test_same_seed_repeats_the_same_counts():
    # A private Random instance initialized with the same seed repeats its draws.
    hole = "As Kh".split()
    first = montecarlo.simulate(hole, [], 2_000, seed=17)
    second = montecarlo.simulate(hole, [], 2_000, seed=17)
    assert first == second


def test_different_seeds_change_preflop_counts():
    # Different seeded draw sequences give different counts for this 2,000-trial spot.
    hole = "As Kh".split()
    first = montecarlo.simulate(hole, [], 2_000, seed=17)
    second = montecarlo.simulate(hole, [], 2_000, seed=29)
    assert first != second


def test_evaluated_hands_have_distinct_cards_and_the_known_flop(monkeypatch):
    # Each evaluated hand has two hole cards and five board cards, including the known flop.
    recorded = []
    original_evaluate = montecarlo.evaluate

    def recording_evaluate(cards):
        recorded.append(list(cards))
        return original_evaluate(cards)

    monkeypatch.setattr(montecarlo, "evaluate", recording_evaluate)
    board = "Qh 7c 2s".split()
    montecarlo.simulate("As Kh".split(), board, 300, seed=5)

    assert recorded
    assert all(len(cards) == 7 and len(set(cards)) == 7 for cards in recorded)
    assert all(set(board).issubset(cards) for cards in recorded)


def test_turn_equity_agrees_with_exact_enumeration_within_four_standard_errors():
    # Four binomial standard errors allow ordinary sampling variation around exact equity.
    hole = "Ah Kh".split()
    board = "Qh Jd 2c 7s".split()
    n = 20_000
    exact = equity_from_counts(*exact_equity(hole, board))
    sampled = equity_from_counts(*montecarlo.simulate(hole, board, n, seed=1))
    assert abs(sampled - exact) < 4 * standard_error(exact, n)


def test_preflop_pair_of_aces_has_expected_equity():
    # Pocket aces have about 85.2% heads-up equity against a random hand.
    counts = montecarlo.simulate("As Ah".split(), [], 20_000, seed=2)
    assert abs(equity_from_counts(*counts) - 0.852) < 0.02


def test_unbeatable_river_royal_flush_wins_every_trial():
    # Hero's spade royal flush uses both hole cards, so no opponent can tie or beat it.
    counts = montecarlo.simulate("As Ks".split(), "Qs Js Ts 2d 3c".split(), 500, seed=3)
    assert counts == (500, 0, 0)


@pytest.mark.parametrize(
    ("hole", "board", "n"),
    [
        ("As Kh", "As 7c 2s", 10),
        ("As Kh", "7c 2s 9d", 0),
        ("As Kh", "7c 2s 9d", -5),
        ("As", "7c 2s 9d", 10),
        ("As Kh", "7c 2s 9d 4h 5c 6d", 10),
        ("Ax Kh", "7c 2s 9d", 10),
    ],
    ids=["duplicate", "zero-n", "negative-n", "one-card-hole", "six-card-board", "bad-card"],
)
def test_invalid_inputs_raise_value_error(hole, board, n):
    # Each case violates a required card or simulation-count constraint.
    with pytest.raises(ValueError):
        montecarlo.simulate(hole.split(), board.split(), n, seed=7)
