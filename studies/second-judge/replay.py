"""Replay confidence routing with a fallible second judge, using released score pairs."""
import hashlib
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "transfer" / "replication-scores.json"


def preference(scores):
    left, right = scores
    return (left > right) - (left < right)


def priority(row):
    left, right = row["S"]
    tie = hashlib.sha256(f"{row['task']}|{row['id']}".encode()).digest()
    return abs(left - right), tie


def score(rows, judge, slots):
    ordered = sorted(rows, key=priority)
    result = Counter(items=len(rows), slots=slots, base_errors=0, captured=0,
                     fixes=0, regressions=0, reviewer_ties=0, final_errors=0)
    for rank, row in enumerate(ordered):
        base = preference(row["S"])
        final = base
        # The archive stores the benchmark-preferred response first.
        result["base_errors"] += base != 1
        if rank < slots:
            result["captured"] += base != 1
            decision = preference(row[judge])
            result["reviewer_ties"] += decision == 0
            if decision:
                final = decision
            result["fixes"] += base != 1 and final == 1
            result["regressions"] += base == 1 and final != 1
        result["final_errors"] += final != 1
    return result


def replay():
    manifest = (DATA.parent / "artifacts.sha256").read_text().splitlines()
    digest = next(line.split()[0] for line in manifest if line.split()[-1] == DATA.name)
    if hashlib.sha256(DATA.read_bytes()).hexdigest() != digest:
        raise ValueError("released input digest mismatch")
    rows = list(json.loads(DATA.read_text()).values())
    output = {}
    for judge in ("E", "P"):
        tasks = {}
        total = Counter()
        for task in sorted({r["task"] for r in rows}):
            panel = [r for r in rows if r["task"] == task]
            tasks[task] = score(panel, judge, len(panel) // 5)
            total.update(tasks[task])
        output[judge] = {"tasks": tasks, "total": total}
    return output


if __name__ == "__main__":
    print(json.dumps(replay(), indent=2, sort_keys=True))
