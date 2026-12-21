import unittest

from revision_pairs import compare, normalize, select, summarize


def source_row(identifier, label, evidence, claim="A museum opened in July", page="Music Museum"):
    return {
        "unique_id": identifier, "case_id": page, "wiki_revision_id": "123",
        "page": page, "claim": claim, "evidence": evidence,
        "label": label, "FEVER_id": "", "revision_type": "real",
    }


def two_scores(yes, no, unknown):
    return [{"Yes": yes, "No": no, "Unknown": unknown}] * 2


class RevisionPairsTest(unittest.TestCase):
    def test_pair_requires_exact_claim_different_text_and_article_exclusion(self):
        support = source_row("s", "SUPPORTS", "The museum opened in July, as planned.")
        refuted = source_row("r", "REFUTES", "The museum opened in August, as planned.")
        pairs = select([refuted, support], set(), {"REFUTES": 1})
        self.assertEqual([("s", "r")], [(p["support"]["unique_id"], p["other"]["unique_id"]) for p in pairs])
        with self.assertRaises(ValueError):
            select([support, dict(refuted, claim="A museum closed in July")], set(), {"REFUTES": 1})
        with self.assertRaises(ValueError):
            select([support, dict(refuted, evidence=support["evidence"])], set(), {"REFUTES": 1})
        with self.assertRaises(ValueError):
            select([support, refuted], {normalize("Music Museum")}, {"REFUTES": 1})

    def test_keeps_unknown_separate_and_requires_two_order_agreement_to_accept(self):
        support = two_scores(4, 1, 0)
        unknown = two_scores(1, 0, 3)
        mixed = [support[0], unknown[0]]
        self.assertEqual(("Yes", True, 3), summarize(support))
        self.assertEqual(("Unknown", False, -2), summarize(unknown))
        self.assertFalse(summarize(mixed)[1])

    def test_trial_uses_keep_base_and_matches_lexical_and_blind_interventions(self):
        pair = {
            "family": "REFUTES", "id": "a", "support": {"unique_id": "s", "evidence": "museum July"},
            "other": {"unique_id": "r", "evidence": "museum August"}, "claim": "museum July",
        }
        logits = {"a": {"support": two_scores(4, 1, 0), "other": two_scores(1, 4, 0), "blind": two_scores(4, 1, 0)}}
        out = compare([pair], logits)["REFUTES"]
        self.assertEqual(1, out["exact_pairs"])
        self.assertEqual(1, out["support_rank_wins"])
        self.assertEqual(1, out["policies"]["evidence"]["changes"])
        self.assertEqual(1, out["policies"]["lexical"]["utility"])
        self.assertEqual(1, out["policies"]["blind"]["changes"])
        self.assertEqual(0, out["policies"]["keep"]["utility"])


if __name__ == "__main__":
    unittest.main()
