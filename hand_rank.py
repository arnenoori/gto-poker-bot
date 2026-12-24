"""Ranks Texas hold'em hands. The simulator and the fixed strategy both use this."""
from collections import Counter

HIGH_CARD, PAIR, TWO_PAIR, TRIPS, STRAIGHT, FLUSH, FULL_HOUSE, QUADS, STRAIGHT_FLUSH = range(9)


def _straight_high(ranks):
    """Top rank of the best straight in ranks, or 0. The ace also plays low."""
    ranks = set(ranks)
    if 14 in ranks:
        ranks.add(1)
    for high in range(14, 4, -1):
        if all(high - i in ranks for i in range(5)):
            return high
    return 0


def hand_rank(cards):
    """Best 5-card hand in cards, a list of 5 to 7 (rank, suit) pairs with ranks 2 to 14.

    Returns (category, tiebreak ranks). A higher tuple wins and an equal one splits the pot.
    """
    ranks = sorted((rank for rank, _ in cards), reverse=True)
    counts = Counter(ranks)
    # Ranks with the most copies first, higher ranks first among equals.
    groups = sorted(counts, key=lambda rank: (counts[rank], rank), reverse=True)

    by_suit = {}
    for rank, suit in cards:
        by_suit.setdefault(suit, []).append(rank)
    flush = next((sorted(r, reverse=True) for r in by_suit.values() if len(r) >= 5), None)

    if flush and _straight_high(flush):
        return STRAIGHT_FLUSH, (_straight_high(flush),)
    if counts[groups[0]] == 4:
        return QUADS, (groups[0], max(r for r in ranks if r != groups[0]))
    if counts[groups[0]] == 3 and counts[groups[1]] >= 2:
        # With trips and two pairs, or two sets of trips, the higher rank fills the house.
        return FULL_HOUSE, (groups[0], max(r for r in groups[1:] if counts[r] >= 2))
    if flush:
        return FLUSH, tuple(flush[:5])
    if _straight_high(ranks):
        return STRAIGHT, (_straight_high(ranks),)
    if counts[groups[0]] == 3:
        return TRIPS, (groups[0], *[r for r in ranks if r != groups[0]][:2])
    if counts[groups[0]] == 2 and counts[groups[1]] == 2:
        return TWO_PAIR, (*groups[:2], max(r for r in ranks if r not in groups[:2]))
    if counts[groups[0]] == 2:
        return PAIR, (groups[0], *[r for r in ranks if r != groups[0]][:3])
    return HIGH_CARD, tuple(ranks[:5])
