"""Verify the frozen release and independently audit each recorded queue."""
import hashlib

import replay

HERE = replay.HERE


def top(scores):
    maxima = [i for i, s in enumerate(scores) if s == max(scores)]
    return maxima[0] if len(maxima) == 1 else None


def verify():
    for entry in (HERE / "artifacts.sha256").read_text().splitlines():
        expected, name = entry.split()
        assert hashlib.sha256((HERE / name).read_bytes()).hexdigest() == expected, name
    recorded = replay.load(HERE / "results.json")
    assert replay.dump(replay.evaluate()) == (HERE / "results.json").read_text()
    assert replay.load(HERE / "selection.json")["alpha"] == 0
    scores = replay.load(HERE / "scores.json")
    gold = replay.load(HERE / "key.json")
    identity = replay.load(HERE / "identity.json")
    assert set(scores) == set(gold) and len(scores) == 343
    assert len(set(gold.values())) == 4 and not identity["excluded"]
    for task, expected in recorded["outcomes"].items():
        rows = []
        for key, pair in scores.items():
            if key.split("|")[0] != task:
                continue
            s, e = top(pair["S"]), top(pair["E"])
            end = s if e is None else e
            s_rank = sorted(pair["S"])
            rank = (s_rank[-1] - s_rank[-2], hashlib.sha256(key.encode()).digest())
            rows.append((rank, s == gold[key], end == gold[key], s != end))
        rows.sort()
        assert len(rows) == identity["kept"][task]
        initial = sum(not old for _, old, _, _ in rows)

        def counts(reviewed):
            fixes = sum(not old and new for _, old, new, _ in reviewed)
            regressions = sum(old and not new for _, old, new, _ in reviewed)
            switches = sum(changed for _, _, _, changed in reviewed)
            return fixes, regressions, initial - fixes + regressions, switches

        def expected_counts(arm):
            return tuple(arm[k] for k in ("fixes", "regressions", "final_errors", "switches"))

        assert counts([]) == expected_counts(expected["keep"])
        assert counts(rows) == expected_counts(expected["all_delegate"])
        dissent_first = sorted(rows, key=lambda row: not row[3])
        for pct, cell in expected["budgets"].items():
            slots = len(rows) * int(pct) // 100
            assert counts(rows[:slots]) == expected_counts(cell["confidence"])
            assert counts(dissent_first[:slots]) == expected_counts(cell["selected"])
    print("343 score pairs; exact reconstruction and independent queue counts passed.")


if __name__ == "__main__":
    verify()
