"""Reproduce the post-hoc, equal-decision-change comparison from pinned scores."""

import hashlib
import json
import math
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

SOURCE = Path(__file__).resolve().parent.parent / "fresh-deferral"
sys.path.insert(0, str(SOURCE))
import replay as frozen


def checked(condition, message):
    if not condition:
        raise ValueError(message)


def read_json(path):
    def unique_object(pairs):
        obj = dict(pairs)
        checked(len(obj) == len(pairs), f"Duplicate JSON key in {path}")
        return obj

    return json.loads(path.read_text(), object_pairs_hook=unique_object)


def top(scores):
    highest = max(scores)
    winners = [index for index, value in enumerate(scores) if value == highest]
    return winners[0] if len(winners) == 1 else None


def select(panel, alpha):
    """Build queues and sets without accepting or reading an outcome key."""
    checked(alpha == 0, "Stable partition audit requires frozen alpha=0.")
    decisions = {key: (top(row["S"]), top(row["E"])) for key, row in panel.items()}

    def rank(key):
        runner_up, highest = sorted(panel[key]["S"])[-2:]
        return highest - runner_up, hashlib.sha256(key.encode()).digest()

    confidence = sorted(panel, key=rank)
    eligible = {key for key, (base, review) in decisions.items()
                if review is not None and base != review}
    changing_queue = [key for key in confidence if key in eligible]
    rule = changing_queue + [key for key in confidence if key not in eligible]
    checked((confidence, rule) == frozen.queues(panel, alpha),
            "Independent ranking disagrees with the frozen policy.")
    slots = len(panel) // 5
    confidence_changes = [key for key in confidence[:slots] if key in eligible]
    target = len(confidence_changes)
    matched = changing_queue[:target]
    checked(len(matched) == target, "Fewer eligible changes than confidence target.")
    # Check every review quota, including zero and delegation of the full panel.
    for quota in range(len(panel) + 1):
        prefix_changes = [key for key in confidence[:quota] if key in eligible]
        checked(prefix_changes == changing_queue[:len(prefix_changes)],
                f"Change matching failed at quota {quota}.")
    return decisions, dict(confidence=confidence[:slots], original_rule=rule[:slots],
                           matched_rule=matched), changing_queue


def effect(decisions, gold, selected):
    categories = Counter()
    for key in selected:
        base, review = decisions[key]
        if review is None or review == base:
            categories["unchanged"] += 1
        elif review == gold[key]:
            categories["fixed"] += 1
        elif base == gold[key]:
            categories["regressed"] += 1
        else:
            categories["wrong_to_wrong"] += 1
    base_errors = sum(base != gold[key] for key, (base, _) in decisions.items())
    fixes = categories["fixed"]
    regressions = categories["regressed"]
    return dict(fixes=fixes, regressions=regressions, final_errors=base_errors - fixes + regressions,
                base_errors=base_errors, wrong_to_wrong=categories["wrong_to_wrong"],
                unchanged=categories["unchanged"],
                switches=len(selected) - categories["unchanged"])


def uniform_change_effect(decisions, gold, eligible, target):
    """Return exact multivariate hypergeometric expectations and net-fix counts."""
    size = len(eligible)
    count = effect(decisions, gold, eligible)
    fixes, regressions, neutral = (count[name] for name in
                                   ("fixes", "regressions", "wrong_to_wrong"))
    distribution = Counter()
    for fixed in range(min(target, fixes) + 1):
        for regressed in range(min(target - fixed, regressions) + 1):
            other = target - fixed - regressed
            if other <= neutral:
                distribution[fixed - regressed] += (
                    math.comb(fixes, fixed) * math.comb(regressions, regressed)
                    * math.comb(neutral, other))
    total = math.comb(size, target)
    checked(sum(distribution.values()) == total, "Random-control mass does not reconcile.")
    expectation = {name: Fraction(value * target, size) if size else Fraction(0)
                   for name, value in (("fixes", fixes), ("regressions", regressions),
                                       ("wrong_to_wrong", neutral))}
    net = expectation["fixes"] - expectation["regressions"]
    checked(net == Fraction(sum(k * n for k, n in distribution.items()), total),
            "Random-control expectation does not reconcile.")
    expectation["net_fixes"] = net
    expectation["final_errors"] = count["base_errors"] - net
    return dict(expected={k: str(v) for k, v in expectation.items()},
                exact_direction_probabilities={
                    direction: str(Fraction(sum(count for net, count in distribution.items()
                                                if (net > 0) - (net < 0) == sign), total))
                    for direction, sign in (("improves", 1), ("ties", 0), ("worsens", -1))
                }, eligible_outcomes=count, equally_likely_subsets=total,
                net_fix_subset_counts=dict(sorted(distribution.items())))


def pair(first, second):
    return dict(intersection=len(first & second), left_only=len(first - second),
                right_only=len(second - first), union=len(first | second))


def evaluate():
    hashes = {}
    for entry in (SOURCE / "artifacts.sha256").read_text().splitlines():
        digest, name = entry.split()
        checked(hashlib.sha256((SOURCE / name).read_bytes()).hexdigest() == digest, name)
        hashes[name] = digest
    scores = read_json(SOURCE / "scores.json")
    identity = read_json(SOURCE / "identity.json")
    alpha = read_json(SOURCE / "selection.json")["alpha"]
    panels = frozen.panels(scores)
    checked(len(scores) == 343 and not identity["excluded"], "Wrong source universe.")
    checked({task: len(rows) for task, rows in panels.items()} == identity["kept"],
            "Task coverage differs from audited upstream identity.")
    for key, row in scores.items():
        checked(set(row) == {"S", "E"} and all(
            len(values) == 4 and all(type(v) in (int, float) and math.isfinite(v) for v in values)
            for values in row.values()), f"Invalid score row {key}.")
    selected = {task: select(panel, alpha) for task, panel in panels.items()}
    gold = read_json(SOURCE / "key.json")
    checked(set(gold) == set(scores) and all(type(x) is int and x in range(4) for x in gold.values()),
            "Gold key and score rows do not align.")
    original = read_json(SOURCE / "results.json")["outcomes"]
    tasks = {}
    for task, (decisions, slots_by_arm, eligible) in selected.items():
        eligible_set = set(eligible)
        sets = {arm: set(keys) for arm, keys in slots_by_arm.items()}
        changes = {arm: keys & eligible_set for arm, keys in sets.items()}
        grades = {arm: effect(decisions, gold, keys) for arm, keys in slots_by_arm.items()}
        for arm, upstream in (("confidence", "confidence"), ("original_rule", "selected")):
            source_cell = original[task]["budgets"]["20"][upstream]
            checked(len(sets[arm]) == source_cell["slots"] and
                    all(grades[arm][f] == source_cell[f] for f in
                        ("fixes", "regressions", "final_errors", "base_errors", "switches")),
                    f"{task} {arm} diverges from original report.")
        checked(changes["confidence"] == changes["matched_rule"], "Changed item sets differ.")
        extra = changes["original_rule"] - changes["matched_rule"]
        extra_grade = effect(decisions, gold, extra)
        checked(grades["original_rule"]["final_errors"] == grades["matched_rule"]["final_errors"]
                - extra_grade["fixes"] + extra_grade["regressions"], "Extra changes do not reconcile.")
        comparisons = (("confidence", "original_rule"), ("confidence", "matched_rule"),
                       ("original_rule", "matched_rule"))
        tasks[task] = dict(
            items=len(decisions), confidence_slots=len(sets["confidence"]),
            target=len(changes["confidence"]), all_prefixes_checked=len(decisions) + 1,
            base_top_ties=sum(base is None for base, _ in decisions.values()),
            reviewer_top_ties=sum(review is None for _, review in decisions.values()),
            eligible_disagreements=len(eligible), outcomes=grades, extra_original_changes=extra_grade,
            changes_by_arm={arm: sorted(keys) for arm, keys in changes.items()},
            slot_ids=slots_by_arm,
            distinct_review_slot_overlap={f"{a}_vs_{b}": pair(sets[a], sets[b]) for a, b in comparisons},
            distinct_decision_change_overlap={f"{a}_vs_{b}": pair(changes[a], changes[b])
                                              for a, b in comparisons},
            uniform_changes=uniform_change_effect(decisions, gold, eligible, len(changes["confidence"])))
    return dict(post_hoc=True, frozen_alpha=alpha, source_sha256=hashes, tasks=tasks)


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2, sort_keys=True))
