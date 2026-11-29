import pytest

from backend.stats import equity_from_counts, standard_error


def test_equity_counts_ties_as_half_a_win():
    # Three wins plus half of two ties gives four wins' worth in ten outcomes.
    assert equity_from_counts(3, 2, 5) == 0.4


def test_equity_for_all_wins_and_all_losses():
    # Ten wins give full equity, while ten losses give zero equity.
    assert equity_from_counts(10, 0, 0) == 1.0
    assert equity_from_counts(0, 0, 10) == 0.0


def test_standard_error_at_half_equity_and_zero_equity():
    # sqrt(0.25 / 2000) is about 0.01118, and p=0 makes the numerator zero.
    assert standard_error(0.5, 2_000) == pytest.approx(0.01118, abs=1e-4)
    assert standard_error(0.0, 100) == 0.0


def test_equity_rejects_zero_total_count():
    # Zero outcomes leave the equity denominator at zero, so equity is undefined.
    with pytest.raises(ValueError):
        equity_from_counts(0, 0, 0)
