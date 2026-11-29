"""Rank the best five-card poker hand from five to seven cards."""

from collections import Counter


RANKS = "23456789TJQKA"
SUITS = "cdhs"
RANK_VALUES = {rank: value for value, rank in enumerate(RANKS, start=2)}


def _straight_high(ranks):
    """Return the high card of the best straight, treating ace as low too."""
    values = set(ranks)
    if 14 in values:
        values.add(1)
    return max(
        (high for high in range(5, 15)
         if all(rank in values for rank in range(high - 4, high + 1))),
        default=None,
    )


def evaluate(cards):
    """Return a comparable tuple with the category followed by its tiebreakers."""
    try:
        cards = list(cards)
    except TypeError as exc:
        raise ValueError("cards must contain five to seven cards") from exc

    if not 5 <= len(cards) <= 7:
        raise ValueError("cards must contain five to seven cards")
    if any(
        not isinstance(card, str)
        or len(card) != 2
        or card[0] not in RANK_VALUES
        or card[1] not in SUITS
        for card in cards
    ):
        raise ValueError("each card must have a valid rank and suit")
    if len(set(cards)) != len(cards):
        raise ValueError("duplicate card")

    ranks = [RANK_VALUES[card[0]] for card in cards]
    counts = Counter(ranks)
    grouped = sorted(counts, key=lambda rank: (counts[rank], rank), reverse=True)
    suited_ranks = {
        suit: [RANK_VALUES[card[0]] for card in cards if card[1] == suit]
        for suit in SUITS
    }
    flush_ranks = next((values for values in suited_ranks.values() if len(values) >= 5), None)

    if flush_ranks is not None:
        straight_flush_high = _straight_high(flush_ranks)
        if straight_flush_high is not None:
            return (8, straight_flush_high)

    if counts[grouped[0]] == 4:
        quad = grouped[0]
        kicker = max(rank for rank in counts if rank != quad)
        return (7, quad, kicker)

    trips = [rank for rank in grouped if counts[rank] >= 3]
    if trips:
        trip = trips[0]
        pairs = [rank for rank in counts if rank != trip and counts[rank] >= 2]
        if pairs:
            return (6, trip, max(pairs))

    if flush_ranks is not None:
        return (5, *sorted(flush_ranks, reverse=True)[:5])

    straight_high = _straight_high(ranks)
    if straight_high is not None:
        return (4, straight_high)

    if trips:
        trip = trips[0]
        kickers = sorted((rank for rank in counts if rank != trip), reverse=True)[:2]
        return (3, trip, *kickers)

    pairs = [rank for rank in grouped if counts[rank] >= 2]
    if len(pairs) >= 2:
        high_pair, low_pair = sorted(pairs, reverse=True)[:2]
        kicker = max(rank for rank in counts if rank not in (high_pair, low_pair))
        return (2, high_pair, low_pair, kicker)

    if pairs:
        pair = pairs[0]
        kickers = sorted((rank for rank in counts if rank != pair), reverse=True)[:3]
        return (1, pair, *kickers)

    return (0, *sorted(ranks, reverse=True)[:5])
