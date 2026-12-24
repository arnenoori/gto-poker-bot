import random
import unittest

from heads_up import DECK, play_hand, play_match
from random_agent import RandomAgent


def always(action):
    return lambda view: action


class HeadsUpTest(unittest.TestCase):
    def test_a_fold_is_a_loss(self):
        deck = random.Random(1).sample(DECK, 9)
        self.assertEqual(play_hand((always("fold"), always("call")), deck), -10)
        self.assertEqual(play_hand((always("call"), always("fold")), deck), 20)
        match = play_match(always("fold"), always("call"), 100, seed=1)
        self.assertEqual((match.won, match.lost, match.chips), (0, 1, -15))

    def test_an_agent_ties_with_itself(self):
        match = play_match(always("call"), always("call"), 200, seed=1)
        self.assertEqual((match.chips, match.chips_error), (0, 0))

    def test_raises_stop_at_four_bets_a_street(self):
        deck = [(14, "S"), (14, "H"), (7, "D"), (2, "C"), (14, "D"), (9, "S"), (9, "H"), (4, "C"), (3, "D")]
        self.assertEqual(play_hand((always("raise"), always("raise")), deck), 4 * 4 * 20)

    def test_same_seed_same_result(self):
        runs = [play_match(always("call"), RandomAgent(3).act, 200, seed=3) for _ in range(2)]
        self.assertEqual(*runs)


if __name__ == "__main__":
    unittest.main()
