import itertools
import random
import unittest
from collections import Counter

from hand_rank import FULL_HOUSE, PAIR, STRAIGHT, TWO_PAIR, hand_rank


def cards(text):
    return [("23456789TJQKA".index(c[0]) + 2, c[1]) for c in text.split()]


def rank_five(hand):
    """Independent check: the rules for exactly five cards, written the simple way."""
    ranks = sorted((r for r, _ in hand), reverse=True)
    if ranks == [14, 5, 4, 3, 2]:
        ranks = [5, 4, 3, 2, 1]
    groups = sorted(((n, r) for r, n in Counter(ranks).items()), reverse=True)
    shape = [n for n, _ in groups]
    flush = len({s for _, s in hand}) == 1
    straight = shape == [1] * 5 and ranks[0] - ranks[4] == 4
    category = (
        8 if flush and straight else 7 if shape == [4, 1] else 6 if shape == [3, 2]
        else 5 if flush else 4 if straight else 3 if shape == [3, 1, 1]
        else 2 if shape == [2, 2, 1] else 1 if shape == [2, 1, 1, 1] else 0
    )
    return category, [r for _, r in groups]


class HandRankTest(unittest.TestCase):
    def test_matches_best_five_of_seven(self):
        rng = random.Random(1)
        deck = [(rank, suit) for rank in range(2, 15) for suit in "SHDC"]
        for _ in range(5000):
            deal = rng.sample(deck, 9)
            board, one, two = deal[:5], deal[5:7], deal[7:]
            best = [max(rank_five(h) for h in itertools.combinations(board + hole, 5)) for hole in (one, two)]
            mine = [hand_rank(board + hole) for hole in (one, two)]
            self.assertEqual([b[0] for b in best], [m[0] for m in mine], deal)
            self.assertEqual((best[0] > best[1], best[0] == best[1]), (mine[0] > mine[1], mine[0] == mine[1]), deal)

    def test_hands_the_old_code_got_wrong(self):
        self.assertEqual(hand_rank(cards("TS JH QD KC AS 2H 3D"))[0], STRAIGHT)
        self.assertEqual(hand_rank(cards("5S 6H 7D 8C 9S 9H 2D"))[0], STRAIGHT)
        self.assertEqual(hand_rank(cards("5S 5H 5D 8C 8S 9H 2D"))[0], FULL_HOUSE)
        self.assertEqual(hand_rank(cards("5S 5H 7D 7C 9S 9H 2D"))[0], TWO_PAIR)
        self.assertEqual(hand_rank(cards("KS KH 7D 4C 2S"))[0], PAIR)
        self.assertGreater(hand_rank(cards("KS KH 7D 4C 2S")), hand_rank(cards("QS QH AD JC 9S")))


if __name__ == "__main__":
    unittest.main()
