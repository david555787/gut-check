import random
from itertools import combinations

import pytest

from backend.evaluator import evaluate


def h(cards):
    return cards.split()


def test_category_ordering():
    # Five consecutive hearts make a king-high straight flush.
    straight_flush = evaluate(h("9h Th Jh Qh Kh"))
    # Four aces make four of a kind.
    four_of_a_kind = evaluate(h("Ac Ad Ah As 2c"))
    # Three kings and two deuces make a full house.
    full_house = evaluate(h("Kc Kd Kh 2s 2d"))
    # Five hearts without consecutive ranks make a flush.
    flush = evaluate(h("Ah Jh 8h 5h 2h"))
    # Nine through king in mixed suits make a straight.
    straight = evaluate(h("9c Td Jh Qs Kc"))

    assert [hand[0] for hand in (straight_flush, four_of_a_kind, full_house, flush, straight)] == [8, 7, 6, 5, 4]
    assert straight_flush > four_of_a_kind > full_house > flush > straight


def test_wheel_and_straight_high_cards():
    # Ace plays low in A-2-3-4-5, making a five-high straight.
    wheel = evaluate(h("Ah 2d 3c 4s 5h"))
    # Two through six makes a six-high straight and beats the wheel.
    six_high = evaluate(h("2h 3d 4c 5s 6h"))
    # T-J-Q-K-A makes an ace-high straight and beats six-high.
    broadway = evaluate(h("Th Js Qc Kd Ah"))
    # Q-K-A-2-3 wraps around the ace and is only ace-high card.
    wraparound = evaluate(h("Qh Kd Ac 2s 3h"))

    assert wheel[0] == 4
    assert six_high[0] == 4
    assert broadway[0] == 4
    assert broadway > six_high > wheel
    assert wraparound[0] == 0


def test_pair_kicker_decides():
    # Both hands pair aces, so the king kicker beats the queen kicker.
    king_kicker = evaluate(h("Ah Ad Kc 5s 2d"))
    queen_kicker = evaluate(h("As Ac Qd Jh Tc"))

    assert king_kicker[0] == queen_kicker[0] == 1
    assert king_kicker > queen_kicker


def test_two_pair_kicker_decides():
    # Both hands have aces and kings; the queen kicker beats the jack.
    queen_kicker = evaluate(h("Ah Ad Kc Kd Qs"))
    jack_kicker = evaluate(h("As Ac Kh Ks Jd"))

    assert queen_kicker[0] == jack_kicker[0] == 2
    assert queen_kicker > jack_kicker


def test_seven_cards_with_two_trips_choose_best_full_house():
    # Three aces and three kings use aces as the trips and kings as the pair.
    seven_cards = evaluate(h("Ah Ad Ac Kd Kh Ks 2c"))
    best_five = evaluate(h("Ah Ad Ac Kd Kh"))

    assert seven_cards[0] == 6
    assert seven_cards == best_five


def test_seven_cards_with_three_pairs_choose_highest_two():
    # Aces and kings are the top pairs, with a queen as the best kicker.
    seven_cards = evaluate(h("Ah Ad Kh Kd Qh Qd 2c"))
    best_five = evaluate(h("Ah Ad Kh Kd Qh"))

    assert seven_cards[0] == 2
    assert seven_cards == best_five


def test_seven_cards_with_six_suited_choose_top_five_flush_cards():
    # Six hearts make a flush that uses A-K-Q-9-5 and leaves out the deuce.
    seven_cards = evaluate(h("Ah Kh Qh 9h 5h 2h 3c"))
    best_five = evaluate(h("Ah Kh Qh 9h 5h"))

    assert seven_cards[0] == 5
    assert seven_cards == best_five


def test_board_plays_for_both_seven_card_hands():
    # The royal flush on the board is the identical best five for both hands.
    first = evaluate(h("Ah Kh Qh Jh Th 2c 3d"))
    second = evaluate(h("Ah Kh Qh Jh Th 4s 5c"))

    assert first[0] == second[0] == 8
    assert first == second


def test_suits_alone_do_not_break_a_tie():
    # Both hands have ace-high A-K-Q-J-9; changing suits does not change rank.
    first = evaluate(h("Ah Kd Qc Js 9h"))
    second = evaluate(h("As Kh Qd Jc 9s"))

    assert first[0] == second[0] == 0
    assert first == second


@pytest.mark.parametrize(
    "cards",
    [
        "Ah Ah Kd Qs Jc",  # The same physical ace appears twice.
        "Ah Kd Qc Js",  # Four cards cannot form a five-card hand.
        "Ah Kd Qc Js Tc 9h 8d 7c",  # Eight cards exceed the seven-card limit.
        "1h Kd Qc Js Tc",  # Rank 1 is not a valid rank.
        "Ax Kd Qc Js Tc",  # Suit x is not a valid suit.
    ],
)
def test_invalid_cards_raise_value_error(cards):
    with pytest.raises(ValueError):
        evaluate(h(cards))


def test_seven_cards_choose_six_high_straight_flush_over_wheel():
    # Six consecutive hearts make a six-high straight flush, which beats the wheel.
    six_high = evaluate(h("Ah 2h 3h 4h 5h 6h 9c"))
    wheel = evaluate(h("Ah 2h 3h 4h 5h Kc Qd"))

    assert six_high[0] == wheel[0] == 8
    assert six_high > wheel


def test_four_aces_use_highest_available_kicker():
    # Both hands have four aces, so the king kicker beats the queen kicker.
    king_kicker = evaluate(h("Ah Ad Ac As Kc Kd Kh"))
    queen_kicker = evaluate(h("Ah Ad Ac As Qc Qd Qh"))

    assert king_kicker[0] == queen_kicker[0] == 7
    assert king_kicker > queen_kicker


def test_two_pair_board_plays_for_both_hands():
    # The board's aces, kings, and queen beat both players' hole-card kickers.
    first = evaluate(h("Ah Ad Kc Kd Qs 2c 3d"))
    second = evaluate(h("Ah Ad Kc Kd Qs 4h 5s"))

    assert first == second


def test_seven_card_score_matches_best_five_card_combination():
    # Every seven-card score must equal the strongest of its 21 five-card hands.
    random.seed(0)
    deck = [rank + suit for rank in "23456789TJQKA" for suit in "cdhs"]

    for _ in range(2000):
        seven_cards = random.sample(deck, 7)
        best_five = max(evaluate(five_cards) for five_cards in combinations(seven_cards, 5))
        assert evaluate(seven_cards) == best_five


def test_non_string_card_raises_value_error():
    # A number is not a card string and must be rejected.
    with pytest.raises(ValueError):
        evaluate(["Ah", "Kd", "Qc", "Js", 5])


def test_card_string_with_wrong_length_raises_value_error():
    # A three-character string cannot be a rank-and-suit card.
    with pytest.raises(ValueError):
        evaluate(["Ahh", "Kd", "Qc", "Js", "Tc"])
