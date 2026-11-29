import pytest
from backend.enumerate import exact_equity


def test_river_royal_flush_on_board_ties_every_opponent():
    assert exact_equity("2c 3d".split(), "Ah Kh Qh Jh Th".split()) == (0, 990, 0)


def test_turn_royal_flush_in_hand_beats_every_opponent_and_runout():
    assert exact_equity("Th 2c".split(), "Ah Kh Qh Jh".split()) == (45_540, 0, 0)


@pytest.mark.parametrize(
    ("hole", "board"),
    [
        ("Ah Ah", "Kd Qs Jc Tc"),
        ("Ah Kd", "Qc Js Tc Ah"),
        ("Ah Kd", "Qc Js Tc"),
        ("Ah Kd", "Qc Js Tc 9h 8d 7c"),
        ("Ax Kd", "Qc Js Tc 9h"),
    ],
)
def test_invalid_inputs_raise_value_error(hole, board):
    with pytest.raises(ValueError):
        exact_equity(hole.split(), board.split())


def test_exact_river_unbeatable_royal_flush_wins_all_990():
    # Hero's spade royal flush cannot be tied or beaten by any of the 990 opponent hands.
    assert exact_equity("As Ks".split(), "Qs Js Ts 2d 3c".split()) == (990, 0, 0)


def test_exact_river_royal_flush_board_ties_all_990():
    # The royal flush is entirely on the board, so all 990 opponent hands tie.
    assert exact_equity("2c 3d".split(), "As Ks Qs Js Ts".split()) == (0, 990, 0)


def test_exact_turn_quad_aces_win_all_45540():
    # Hero's quad aces cannot be beaten across 1,035 opponent hands and 44 rivers each.
    assert exact_equity("Ah Ad".split(), "Ac As 2d 7h".split()) == (45_540, 0, 0)


def test_exact_river_counts_total_990_on_another_spot():
    # With seven known cards, the 45 unseen cards form 990 opponent pairs.
    counts = exact_equity("Ah Kd".split(), "Qh 7c 2s 9d 4h".split())
    assert sum(counts) == 990


def test_exact_turn_counts_total_45540_on_another_spot():
    # With six known cards, each opponent pair has 44 possible river cards.
    counts = exact_equity("Ah Kd".split(), "Qh 7c 2s 9d".split())
    assert sum(counts) == 45_540


@pytest.mark.parametrize(
    ("hole", "board"),
    [
        ("As Kd", "As 7c 2s 9d"),  # A card cannot appear in both hole and board.
        ("Ah Kd", "Qh 7c 2s"),  # Three board cards are below the four-card minimum.
        ("Ah Kd", "Qh 7c 2s 9d 4h 3c"),  # Six board cards exceed the five-card maximum.
        ("Ah", "Qh 7c 2s 9d"),  # Hero must have exactly two hole cards.
    ],
)
def test_exact_invalid_input_raises_value_error(hole, board):
    with pytest.raises(ValueError):
        exact_equity(hole.split(), board.split())


def test_exact_equity_does_not_mutate_inputs():
    # Enumerating opponent hands must leave the caller's hole and board lists unchanged.
    hole = "Ah Kd".split()
    board = "Qh 7c 2s 9d 4h".split()
    original_hole = hole.copy()
    original_board = board.copy()

    exact_equity(hole, board)

    assert hole == original_hole
    assert board == original_board
