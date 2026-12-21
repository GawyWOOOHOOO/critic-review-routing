"""Frozen policy for abstaining from evidence-based fact-check overrides."""

import argparse
import json
from math import isfinite
from pathlib import Path
import sys

STUDY = Path(__file__).resolve().parent
sys.path.insert(0, str(STUDY.parent / "evidence-revision-pairs"))
from revision_pairs import ORDER, LABEL, rank, write


def mean_scores(orders):
    if len(orders) != 2 or any(set(x) != set(ORDER) or not all(map(isfinite, x.values())) for x in orders):
        raise ValueError("expected two complete finite logit vectors")
    return {label: sum(s[label] for s in orders) / 2 for label in ORDER}


def minimum_margin(orders, label):
    return min(s[label] - max(s[alt] for alt in ORDER if alt != label) for s in orders)


def candidates(rows):
    eligible = []
    for row in rows:
        base_scores, evidence_scores = (mean_scores(row[key]) for key in ("blind", "evidence"))
        base = max(ORDER, key=base_scores.get)
        proposal = max(ORDER, key=evidence_scores.get)
        strength = minimum_margin(row["evidence"], proposal)
        if proposal == base or strength <= 0:
            continue
        mean_scores(row["placebo"])
        placebo_margin = minimum_margin(row["placebo"], proposal)
        eligible.append({
            "id": row["id"], "gold": row["gold"], "base": base, "proposal": proposal,
            "base_gap": base_scores[base] - max(base_scores[k] for k in ORDER if k != base),
            "critic_margin": strength, "placebo_margin": placebo_margin, "passes_veto": placebo_margin <= 0,
        })
    return eligible


def metrics(base_errors, selected):
    repairs = sum(x["proposal"] == x["gold"] for x in selected)
    harms = sum(x["base"] == x["gold"] for x in selected)
    return {"changes": len(selected), "repairs": repairs, "harms": harms,
            "wrong_to_wrong": len(selected) - repairs - harms,
            "final_errors": base_errors - repairs + harms, "utility": repairs - 2 * harms,
            "selected": [x["id"] for x in selected]}


def panel_result(rows):
    base_errors = sum(max(ORDER, key=mean_scores(row["blind"]).get) != row["gold"] for row in rows)
    eligible = candidates(rows)
    adopted = [row for row in eligible if row["passes_veto"]]
    count = len(adopted)
    return {
        "rows": len(rows), "base_errors": base_errors, "eligible": len(eligible),
        "policies": {
            "keep_base": metrics(base_errors, []),
            "evidence_veto": metrics(base_errors, adopted),
            "base_confidence": metrics(base_errors, sorted(
                eligible, key=lambda x: (x["base_gap"], rank("veto-tie", x["id"])))[:count]),
            "critic_confidence": metrics(base_errors, sorted(
                eligible, key=lambda x: (-x["critic_margin"], rank("veto-tie", x["id"])))[:count]),
            "all_eligible": metrics(base_errors, eligible),
        },
        "eligible_decisions": eligible,
    }


def score_log(logs, manifest):
    manifest_rows = [row for pair in manifest for row in pair["views"]]
    if set(logs) != {row["record"] for row in manifest_rows}:
        raise ValueError("score IDs must match the frozen sample")
    by_family = {}
    for family in LABEL.keys() - {"SUPPORTS"}:
        rows = []
        for pair in manifest:
            if pair["family"] == family:
                for row in pair["views"]:
                    rows.append({"id": row["record"], "gold": LABEL[row["label"]], **logs[row["record"]]})
        by_family[family] = panel_result(rows)
    return dict(sorted(by_family.items()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("logits", type=Path)
    args = parser.parse_args()
    write(score_log(json.loads(args.logits.read_text()), json.loads((STUDY / "selection.json").read_text())))
