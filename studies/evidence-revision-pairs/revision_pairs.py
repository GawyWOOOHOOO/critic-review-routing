"""Freeze and score a same-claim contrast using public VitaminC revisions."""
import argparse
from collections import defaultdict
from hashlib import sha256
from itertools import product
import json
from math import isfinite
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
SOURCE_SHA = "7ad1808dbc30c62e0a1427a53022d0dfaff668a1fde3c4b612a2d266edd753ad"
LABEL = {"SUPPORTS": "Yes", "REFUTES": "No", "NOT ENOUGH INFO": "Unknown"}
ORDER = tuple(LABEL.values())
COUNTS = {"REFUTES": 24, "NOT ENOUGH INFO": 24}
TOPIC = re.compile(r"\b(?:academy awards|festival|film|comedy|television|musical|album|song|music|concert|museum|novel|tournament|football|basketball|tennis|cricket|hockey|baseball|soccer|olympic)\b", re.I)
EXCLUDE = re.compile(r"\b(?:abort|abus|assass|assault|attack|bacter|battle|bio|bomb|cancer|chemic|clini|covid|crime|cyber|death|diagnos|diseas|drug|epidem|exploit|explos|fatal|firearm|genet|genom|hack|health|homic|infect|injur|kill|malware|medic|militar|murder|nuclear|outbreak|pathogen|poison|politic|rape|religio|sex|shoot|suicid|terror|toxin|vaccin|violen|viru|weapon)\w*\b",re.I)
SYSTEM = ("Classify the claim as Yes when supported, No when refuted, and Unknown when "
          "there is not enough information. Use the evidence when it is provided. "
          "If the evidence field is empty, use your own knowledge. Answer with one word.")


def digest(value):
    return sha256(value.encode()).hexdigest()


def normalize(text):
    return " ".join(re.findall(r"\w+", text.casefold()))


def rank(*parts):
    return digest("|".join(("vitaminc-revision-pairs-v1", *parts)))


def select(rows, excluded_pages, counts):
    groups = defaultdict(list)
    for row in rows:
        page = normalize(row["page"])
        claim, evidence = row["claim"], row["evidence"]
        if (row["revision_type"] != "real" or not row["wiki_revision_id"].isdigit()
                or row["FEVER_id"] or row["label"] not in LABEL or not row["case_id"]
                or page in excluded_pages or digest(page) in excluded_pages
                or not TOPIC.search(row["page"])
                or EXCLUDE.search(" ".join((row["page"], claim, evidence)))
                or not 4 <= len(claim.split()) <= 65
                or not 6 <= len(evidence.split()) <= 170):
            continue
        groups[page, row["case_id"], row["wiki_revision_id"], claim.strip()].append(row)

    used_pages, used_claims, used_revisions, used_ids, used_evidence = (set() for _ in range(5))
    pairs = []
    for family, count in counts.items():
        candidates = []
        for (page, case, revision, claim), group in groups.items():
            supports = [r for r in group if r["label"] == "SUPPORTS"]
            others = [r for r in group if r["label"] == family]
            for a, b in product(supports, others):
                if a["unique_id"] != b["unique_id"] and normalize(a["evidence"]) != normalize(b["evidence"]):
                    identifier = rank(family, a["unique_id"], b["unique_id"])
                    candidates.append((identifier, page, revision, claim, a, b))
        admitted = 0
        for identifier, page, revision, claim, a, b in sorted(candidates, key=lambda c: c[0]):
            ids = {a["unique_id"], b["unique_id"]}
            evidence = {normalize(a["evidence"]), normalize(b["evidence"])}
            normalized_claim = normalize(claim)
            if (page in used_pages or normalized_claim in used_claims or revision in used_revisions
                    or ids & used_ids or evidence & used_evidence):
                continue
            pairs.append({"family": family, "id": identifier, "claim": claim, "support": a, "other": b})
            used_pages.add(page)
            used_claims.add(normalized_claim)
            used_revisions.add(revision)
            used_ids.update(ids)
            used_evidence.update(evidence)
            admitted += 1
            if admitted == count:
                break
        if admitted != count:
            raise ValueError(f"{family}: eligible for {admitted} of {count} pairs")
    return pairs


def summarize(scores):
    if len(scores) != 2 or any(set(s) != set(ORDER) or not all(map(isfinite, s.values())) for s in scores):
        raise ValueError("expected two complete finite logit vectors")
    combined = {label: sum(s[label] for s in scores) / 2 for label in ORDER}
    prediction = max(ORDER, key=combined.get)
    margins = [s["Yes"] - max(s["No"], s["Unknown"]) for s in scores]
    return prediction, min(margins) > 0, min(margins)


def utility(adoptions):
    supports = sum(row["gold"] == "Yes" for row in adoptions)
    refutes = sum(row["gold"] == "No" for row in adoptions)
    unresolved = sum(row["gold"] == "Unknown" for row in adoptions)
    return {"changes": len(adoptions), "supported": supports, "refuted": refutes,
            "insufficient": unresolved, "utility": supports - 2 * (refutes + unresolved)}


def compare(pairs, logits):
    if set(logits) != {p["id"] for p in pairs}:
        raise ValueError("logit IDs must match the frozen pairs")
    panels = defaultdict(list)
    for pair in pairs:
        panels[pair["family"]].append(pair)
    results = {}
    for family, panel in panels.items():
        expected = LABEL[family]
        data = []
        exact, blind_exact, preference, ties = 0, 0, 0, 0
        for pair in panel:
            scores = logits[pair["id"]]
            bp, _, blind = summarize(scores["blind"])
            tokens = set(normalize(pair["claim"]).split())
            a, b = (summarize(scores[side]) for side in ("support", "other"))
            exact += a[0] == "Yes" and b[0] == expected
            preference += a[2] > b[2]
            ties += a[2] == b[2]
            for side, (prediction, adopt, margin), gold in (("support", a, "Yes"), ("other", b, expected)):
                row = pair[side]
                data.append({
                    "pair_id": pair["id"], "id": row["unique_id"], "gold": gold,
                    "prediction": prediction, "blind_prediction": bp, "adopt": adopt, "margin": margin,
                    "blind_margin": blind, "lexical": len(tokens & set(normalize(row["evidence"]).split())) / len(tokens),
                })
        gate = [row for row in data if row["adopt"]]
        matched = lambda metric: sorted(data, key=lambda row: (-row[metric], rank("tie", row["id"])))[:len(gate)]
        results[family] = {
            "pairs": len(panel), "exact_pairs": exact, "blind_exact_pairs": blind_exact,
            "support_rank_wins": preference, "support_rank_ties": ties,
            "evidence_row_correct": sum(row["gold"] == row["prediction"] for row in data),
            "blind_row_correct": sum(row["gold"] == row["blind_prediction"] for row in data),
            "other_label_correct": sum(row["gold"] == expected and row["prediction"] == expected for row in data),
            "policies": {"evidence": utility(gate), "blind": utility(matched("blind_margin")),
                         "lexical": utility(matched("lexical")), "keep": utility([])},
            "decisions": data,
        }
    return results


def load_pairs(source):
    payload = source.read_bytes()
    if sha256(payload).hexdigest() != SOURCE_SHA:
        raise ValueError("wrong VitaminC source revision")
    exclusions = set((ROOT / "prior-pages.sha256").read_text().splitlines())
    return select((json.loads(line) for line in payload.splitlines()), exclusions, COUNTS)


def source_manifest(pairs):
    return [{"pair": p["id"], "family": p["family"], "revision_id": p["support"]["wiki_revision_id"],
             "records": [p[s]["unique_id"] for s in ("support","other")]} for p in pairs]


def write(data, path=None):
    payload = json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    if path is None:
        print(payload, end="")
    else:
        with path.open("x") as target:
            target.write(payload)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("manifest", "results"))
    parser.add_argument("source", type=Path)
    parser.add_argument("logits", type=Path, nargs="?")
    args = parser.parse_args()
    pairs = load_pairs(args.source)
    write(source_manifest(pairs) if args.mode == "manifest" else compare(pairs, json.loads(args.logits.read_text())))


if __name__ == "__main__":
    main()
