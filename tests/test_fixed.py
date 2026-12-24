import contextlib
import io
import unittest

from gamer.fixed import calculate_action


def action(board, hole, pot, bet):
    with contextlib.redirect_stdout(io.StringIO()):
        return calculate_action(board.split(), hole.split(), pot, [bet])


class FixedStrategyTest(unittest.TestCase):
    def test_calls_an_all_in_with_the_best_hand_on_the_flop(self):
        self.assertEqual(action("7-S 4-H 2-C", "7-H 7-D", 110, 100), "call")

    def test_a_better_hand_never_folds_where_three_of_a_kind_calls(self):
        for board, hole in (
            ("7-S 4-H 2-C", "7-H 7-D"),  # three of a kind
            ("2-H 3-D 4-H", "5-H 6-C"),  # straight
            ("2-H 7-H 9-H", "K-H 4-H"),  # flush
            ("7-S 4-H 4-C", "7-H 7-D"),  # full house
        ):
            self.assertEqual(action(board, hole, 100, 200), "call", (board, hole))


if __name__ == "__main__":
    unittest.main()
