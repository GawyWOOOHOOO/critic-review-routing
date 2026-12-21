"""Behavior checks for scoring a selective override at matched counts."""
import unittest

from evaluate import candidates, metrics, panel_result


def orders(yes, no, unknown=0.0):
    return [{"Yes": yes, "No": no, "Unknown": unknown}] * 2


def row(identifier, gold, base, proposed, placebo):
    return {"id": identifier, "gold": gold, "blind": base, "evidence": proposed, "placebo": placebo}


class EvidenceVetoTests(unittest.TestCase):
    def test_veto_requires_stable_true_evidence_and_loses_support_under_placebo(self):
        equal = orders(5, 1)
        sample = [
            row("eligible", "Yes", orders(2, 4), equal, orders(1, 2)),
            row("placebo-affirmed", "No", orders(2, 4), equal, equal),
            row("unstable", "Yes", orders(2, 4), [equal[0], {"Yes": 1, "No": 2, "Unknown": 0}], orders(1, 2)),
            row("agrees-with-base", "No", equal, equal, orders(1, 2)),
        ]
        scored = candidates(sample)
        self.assertEqual(["eligible", "placebo-affirmed"], [entry["id"] for entry in scored])
        self.assertEqual([True, False], [entry["passes_veto"] for entry in scored])

    def test_fixed_count_controls_can_apply_harmful_edits_without_label_leakage(self):
        values = [
            row("repair", "Yes", orders(1, 5), orders(4, 1), orders(1, 2)),
            row("harm", "No", orders(1, 2), orders(9, 1), orders(9, 1)),
        ]
        policies = panel_result(values)["policies"]
        self.assertEqual(1, policies["evidence_veto"]["utility"])
        self.assertEqual(-2, policies["base_confidence"]["utility"])
        self.assertEqual(-2, policies["critic_confidence"]["utility"])
        self.assertEqual(0, policies["keep_base"]["utility"])
        matched = ("evidence_veto", "base_confidence", "critic_confidence")
        self.assertEqual({1}, {policies[k]["changes"] for k in matched})
        self.assertEqual(2, policies["all_eligible"]["changes"])

    def test_wrong_to_wrong_edit_is_not_scored_as_a_repair_or_harm(self):
        sample = row("neutral", "Unknown", orders(5, 1), orders(1, 4), orders(1, 2))
        changes = candidates([sample])
        self.assertEqual({"changes": 1, "repairs": 0, "harms": 0, "wrong_to_wrong": 1, "final_errors": 1,
                          "utility": 0, "selected": ["neutral"]}, metrics(1, changes))


if __name__ == "__main__":
    unittest.main()
