import itertools
import unittest
from collections import Counter

from control import effect, select, uniform_change_effect


class ControlTest(unittest.TestCase):
    def test_ties_and_shared_hash_order(self):
        panel = {
            "base tie": {"S": [2, 2, 0, 0], "E": [2, 1, 0, 0]},
            "review tie": {"S": [2, 0, 0, 0], "E": [2, 2, 0, 0]},
            "match": {"S": [2, 0, 0, 0], "E": [2, 0, 0, 0]},
            "disagree 1": {"S": [2, 0, 0, 0], "E": [0, 1, 0, 0]},
            "disagree 2": {"S": [2, 0, 0, 0], "E": [0, 1, 0, 0]},
        }
        _, arms, eligible = select(panel, 0)
        self.assertEqual(arms["confidence"], ["base tie"])
        self.assertEqual(arms["matched_rule"], ["base tie"])
        self.assertEqual(set(eligible), {"base tie", "disagree 1", "disagree 2"})

    def test_uniform_distribution_matches_brute_force(self):
        decisions = {"fix": (1, 0), "regression": (0, 1), "neutral": (1, 2),
                     "fix2": (2, 0)}
        gold = dict.fromkeys(decisions, 0)
        eligible = list(decisions)
        for n in range(len(eligible) + 1):
            counts = Counter()
            for subset in itertools.combinations(eligible, n):
                outcomes = effect(decisions, gold, subset)
                counts[outcomes["fixes"] - outcomes["regressions"]] += 1
            exact = uniform_change_effect(decisions, gold, eligible, n)
            self.assertEqual(exact["net_fix_subset_counts"], counts)
        empty = uniform_change_effect({}, {}, [], 0)
        self.assertEqual(empty["exact_direction_probabilities"]["ties"], "1")


if __name__ == "__main__":
    unittest.main()
