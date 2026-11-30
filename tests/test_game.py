"""Scenario generation contracts for the calibration game."""

import random

from backend.evaluator import RANKS, SUITS


BOARD_LENGTHS = {"preflop": 0, "flop": 3, "turn": 4, "river": 5}


def random_scenario(rng):
    from backend.game import random_scenario as generate

    return generate(rng)


def assert_valid_scenario(scenario):
    assert isinstance(scenario, dict)
    assert set(scenario) == {"hole", "board", "street"}
    assert "true_equity" not in scenario
    assert scenario["street"] in BOARD_LENGTHS
    assert isinstance(scenario["hole"], list)
    assert isinstance(scenario["board"], list)
    assert len(scenario["hole"]) == 2
    assert len(scenario["board"]) == BOARD_LENGTHS[scenario["street"]]
    cards = scenario["hole"] + scenario["board"]
    assert all(isinstance(card, str) and len(card) == 2 for card in cards)
    assert all(card[0] in RANKS and card[1] in SUITS for card in cards)
    assert len(cards) == len(set(cards))


def test_random_scenario_has_valid_cards_and_no_answer():
    scenario = random_scenario(random.Random(1))

    assert_valid_scenario(scenario)


def test_random_scenario_repeats_for_same_seed_and_varies_across_seeds():
    first = random_scenario(random.Random(42))

    assert first == random_scenario(random.Random(42))
    assert any(random_scenario(random.Random(seed)) != first for seed in range(43, 53))


def test_random_scenario_street_weights_over_many_draws():
    rng = random.Random(0)
    counts = dict.fromkeys(BOARD_LENGTHS, 0)

    for _ in range(400):
        scenario = random_scenario(rng)
        assert_valid_scenario(scenario)
        counts[scenario["street"]] += 1

    assert all(count > 0 for count in counts.values())
    assert all(counts[street] > counts["preflop"] for street in ("flop", "turn", "river"))
