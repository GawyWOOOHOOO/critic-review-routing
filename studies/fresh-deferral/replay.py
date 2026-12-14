"""Fit one margin ablation on the old panels and evaluate fixed delegation queues."""

import hashlib
import json
import random
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ALPHAS = (0, .25, .5, 1, 2, 4)


def load(path):
    return json.loads(path.read_text())


def dump(value):
    return json.dumps(value, sort_keys=True, indent=2) + "\n"


def margin(scores):
    first, second = sorted(scores, reverse=True)[:2]
    return first - second


def decision(scores):
    best = max(scores)
    return scores.index(best) if scores.count(best) == 1 else None


def tie(key):
    return hashlib.sha256(key.encode()).digest()


def percentiles(margins):
    by_margin = defaultdict(list)
    for key, value in margins.items():
        by_margin[value].append(key)
    start = 0
    result = {}
    for _, keys in sorted(by_margin.items()):
        midrank = (start + len(keys) / 2) / len(margins)
        result.update(dict.fromkeys(keys, midrank))
        start += len(keys)
    return result


def queues(panel, alpha):
    base = {key: margin(row["S"]) for key, row in panel.items()}
    reviewer = {key: margin(row["E"]) for key, row in panel.items()}
    base_pct = percentiles(base)
    reviewer_pct = percentiles(reviewer)
    confidence = sorted(panel, key=lambda key: (base[key], tie(key)))
    disagreement = []
    for key in confidence:
        first, second = (decision(panel[key][model]) for model in ("S", "E"))
        if second is not None and second != first:
            disagreement.append(key)
    dissent_set = set(disagreement)
    priority = sorted(disagreement, key=lambda k: (
        -(1 - base_pct[k]) * reviewer_pct[k] ** alpha, tie(k)))
    priority.extend(key for key in confidence if key not in dissent_set)
    return confidence, priority


def assess(panel, labels, delegated):
    result = dict(items=len(panel), slots=len(delegated), switches=0, fixes=0,
                  regressions=0, final_errors=0, base_errors=0, reviewer_ties=0,
                  base_ties=0)
    errors = {}
    for key, row in panel.items():
        base = decision(row["S"])
        reviewer = decision(row["E"])
        use_review = key in delegated
        final = reviewer if use_review and reviewer is not None else base
        before, after = base != labels[key], final != labels[key]
        result["switches"] += final != base
        result["fixes"] += before and not after
        result["regressions"] += after and not before
        result["base_errors"] += before
        result["final_errors"] += after
        result["reviewer_ties"] += use_review and reviewer is None
        result["base_ties"] += base is None
        errors[key] = int(after)
    assert result["final_errors"] == result["base_errors"] - result["fixes"] + result["regressions"]
    result["queued_pct"] = 100 * result["slots"] / len(panel)
    result["switched_pct"] = 100 * result["switches"] / len(panel)
    return result, errors


def panels(rows):
    return {task: {k: row for k, row in rows.items() if k.split("|")[0] == task}
            for task in sorted({k.split("|")[0] for k in rows})}


def fit():
    scores, labels = load(ROOT / "scores.json"), load(ROOT / "key.json")
    grid = []
    for alpha in ALPHAS:
        by_task = {}
        for task, panel in panels(scores).items():
            _, priority = queues(panel, alpha)
            grade, _ = assess(panel, labels, set(priority[:len(panel) // 5]))
            by_task[task] = grade["fixes"] - grade["regressions"]
        grid.append(dict(alpha=alpha, net=sum(by_task.values()), task_net=by_task))
    return dict(alpha=max(grid, key=lambda row: row["net"])["alpha"], candidates=grid)


def interval(deltas):
    rng = random.Random(7152)
    samples = sorted(mean(rng.choices(deltas, k=len(deltas))) * 100 for _ in range(5000))
    return dict(observed_pp=mean(deltas) * 100, lower_pp=samples[125], upper_pp=samples[4874])


def evaluate():
    selection = load(HERE / "selection.json")
    assert fit() == selection
    scores, labels = load(HERE / "scores.json"), load(HERE / "key.json")
    assert set(scores) == set(labels)
    for key, row in scores.items():
        assert set(row) == {"S", "E"} and labels[key] in range(4)
        assert all(len(v) == 4 for v in row.values())
    outcomes, pooled = {}, defaultdict(list)
    for task, panel in panels(scores).items():
        confidence, priority = queues(panel, selection["alpha"])
        always_base, base_errors = assess(panel, labels, set())
        always_delegate, _ = assess(panel, labels, set(panel))
        point = dict(keep=always_base, all_delegate=always_delegate, budgets={})
        for pct in (10, 20, 30):
            slots = len(panel) * pct // 100
            conf, conf_errors = assess(panel, labels, set(confidence[:slots]))
            rule, rule_errors = assess(panel, labels, set(priority[:slots]))
            point["budgets"][pct] = dict(
                confidence=conf, selected=rule, uniform_expected={
                    field: always_delegate[field] * slots / len(panel)
                    for field in ("fixes", "regressions", "switches")},
                slot_overlap=len(set(confidence[:slots]) & set(priority[:slots])))
            point["budgets"][pct]["uniform_expected"]["final_errors"] = (
                always_base["base_errors"] +
                (always_delegate["regressions"] - always_delegate["fixes"]) * slots / len(panel))
            if pct == 20:
                for label, control in (("vs_keep", base_errors), ("vs_confidence", conf_errors)):
                    delta = [control[k] - rule_errors[k] for k in sorted(panel)]
                    point[label] = interval(delta)
                    pooled[label].extend(delta)
        outcomes[task] = point
    return dict(selection=selection, outcomes=outcomes, pooled={k: interval(v) for k, v in pooled.items()},
                primary_success=all(v["vs_keep"]["observed_pp"] > 0 and
                                    v["vs_confidence"]["observed_pp"] > 0 for v in outcomes.values()))


if __name__ == "__main__":
    print(dump(fit() if sys.argv[1:] == ["fit"] else evaluate()), end="")
