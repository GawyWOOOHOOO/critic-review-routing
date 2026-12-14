import json
import unittest
from replay import HERE, replay, score


class ReplayTests(unittest.TestCase):
    def test_ties_and_budget(self):
        rows = [
            dict(id=1, task="toy", S=[1, 1], E=[3, 1]),
            dict(id=2, task="toy", S=[2, 1], E=[1, 1]),
            dict(id=3, task="toy", S=[0, 2], E=[3, 0]),
        ]
        got = score(rows, "E", 2)
        self.assertEqual((got["fixes"], got["regressions"], got["reviewer_ties"]), (1, 0, 1))
        self.assertEqual(got["final_errors"], 1)
        self.assertEqual(score(rows, "E", 0)["final_errors"], 2)
        self.assertEqual(score(rows[::-1], "E", 2), got)

    def test_matches_release_and_conserves_errors(self):
        results = replay()
        old = json.loads((HERE.parent / "transfer/replication-results.json").read_text())
        for judge, result in results.items():
            for task, row in result["tasks"].items():
                self.assertEqual(row["captured"], old[judge]["tasks"][task]["confidence"])
                self.assertEqual(row["base_errors"] - row["fixes"] + row["regressions"],
                                 row["final_errors"])
        self.assertEqual(results, json.loads((HERE / "results.json").read_text()))
