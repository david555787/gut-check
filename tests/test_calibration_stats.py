"""Expected calibration calculations for stored equity guesses."""

import pytest

from backend import stats


def record(guess, true_equity, street="river"):
    return {"guess": guess, "true_equity": true_equity, "street": street}


def test_error_means_use_guess_minus_true_equity():
    # Errors 0.1 and -0.2 average to -0.05, their magnitudes to 0.15, and squares to 0.025.
    guesses = [record(0.6, 0.5), record(0.3, 0.5)]

    assert stats.mean_signed_error(guesses) == pytest.approx(-0.05)
    assert stats.mean_abs_error(guesses) == pytest.approx(0.15)
    assert stats.mean_squared_error(guesses) == pytest.approx(0.025)


@pytest.mark.parametrize(
    "function_name",
    ["mean_signed_error", "mean_abs_error", "mean_squared_error"],
)
def test_error_means_reject_empty_guesses(function_name):
    # An empty list has no observations to divide by for any of the three means.
    with pytest.raises(ValueError):
        getattr(stats, function_name)([])


def test_calibration_bins_counts_means_and_threshold():
    # The first two guesses share bin 0, 0.5 is alone in bin 2, and the last three share bin 4.
    guesses = [
        record(0.10, 0.20),
        record(0.15, 0.10),
        record(0.50, 0.45),
        record(0.90, 0.80),
        record(0.85, 0.90),
        record(1.00, 0.95),
    ]

    bins = stats.calibration_bins(guesses, min_count=2)

    assert len(bins) == 5
    for index, bin_ in enumerate(bins):
        assert set(bin_) == {"low", "high", "count", "mean_guess", "mean_true", "enough"}
        assert bin_["low"] == pytest.approx(index / 5)
        assert bin_["high"] == pytest.approx((index + 1) / 5)
    assert bins[0]["count"] == 2
    assert bins[0]["mean_guess"] == pytest.approx(0.125)
    assert bins[0]["mean_true"] == pytest.approx(0.15)
    assert bins[0]["enough"] is True
    assert bins[1]["count"] == 0
    assert bins[1]["mean_guess"] is None
    assert bins[1]["mean_true"] is None
    assert bins[1]["enough"] is False
    assert bins[2]["count"] == 1
    assert bins[2]["mean_guess"] == pytest.approx(0.5)
    assert bins[2]["mean_true"] == pytest.approx(0.45)
    assert bins[2]["enough"] is False
    assert bins[3]["count"] == 0
    assert bins[3]["mean_guess"] is None
    assert bins[3]["mean_true"] is None
    assert bins[3]["enough"] is False
    assert bins[4]["count"] == 3
    assert bins[4]["mean_guess"] == pytest.approx(2.75 / 3)
    assert bins[4]["mean_true"] == pytest.approx(2.65 / 3)
    assert bins[4]["enough"] is True


def test_calibration_bins_include_left_boundary_and_one():
    # A guess of 0.2 starts bin 1, while 1.0 is included in the otherwise right-open final bin.
    bins = stats.calibration_bins([record(0.2, 0.3), record(1.0, 0.9)], min_count=1)

    assert [bin_["count"] for bin_ in bins] == [0, 1, 0, 0, 1]
    assert bins[1]["mean_guess"] == pytest.approx(0.2)
    assert bins[4]["mean_guess"] == pytest.approx(1.0)


def test_calibration_bins_return_empty_bins_for_no_guesses():
    # Five default bins contain zero records, so neither mean exists and none meets min_count.
    bins = stats.calibration_bins([])

    assert len(bins) == 5
    for index, bin_ in enumerate(bins):
        assert bin_["low"] == pytest.approx(index / 5)
        assert bin_["high"] == pytest.approx((index + 1) / 5)
        assert bin_["count"] == 0
        assert bin_["mean_guess"] is None
        assert bin_["mean_true"] is None
        assert bin_["enough"] is False


def test_by_street_groups_only_present_streets():
    # Preflop errors 0.1 and -0.2 average to -0.05 signed and 0.15 absolute; river has one -0.2 error.
    guesses = [
        record(0.6, 0.5, "preflop"),
        record(0.3, 0.5, "preflop"),
        record(0.7, 0.9, "river"),
    ]

    grouped = stats.by_street(guesses)

    assert set(grouped) == {"preflop", "river"}
    assert set(grouped["preflop"]) == {"count", "mean_signed_error", "mean_abs_error"}
    assert grouped["preflop"]["count"] == 2
    assert grouped["preflop"]["mean_signed_error"] == pytest.approx(-0.05)
    assert grouped["preflop"]["mean_abs_error"] == pytest.approx(0.15)
    assert grouped["river"]["count"] == 1
    assert grouped["river"]["mean_signed_error"] == pytest.approx(-0.2)
    assert grouped["river"]["mean_abs_error"] == pytest.approx(0.2)


def test_by_street_returns_empty_mapping_for_no_guesses():
    # With no records, no street can appear in the grouping.
    assert stats.by_street([]) == {}
