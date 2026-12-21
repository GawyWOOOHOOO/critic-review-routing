"""Select previously unused pairs and assign evidence from a different article."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

STUDY = Path(__file__).resolve().parent
sys.path.insert(0, str(STUDY.parent / "evidence-revision-pairs"))
from revision_pairs import COUNTS, SOURCE_SHA, normalize, rank, select, write

IDENTITIES = ("page", "claim", "evidence", "unique_id", "wiki_revision_id", "case_id")


def prepare(source):
    payload = source.read_bytes()
    if sha256(payload).hexdigest() != SOURCE_SHA:
        raise ValueError("wrong source revision")
    rows = [json.loads(line) for line in payload.splitlines()]
    prior_ids = set(json.loads((STUDY / "prior-records.json").read_text()))
    prior = [r for r in rows if r["unique_id"] in prior_ids]
    if len(prior_ids) != 144 or len(prior) != len(prior_ids):
        raise ValueError("prior source records do not resolve uniquely")
    prior_values = {key: {normalize(r[key]) for r in prior} for key in IDENTITIES}
    pairs = select(rows, prior_values["page"], COUNTS)
    flattened = [p[s] for p in pairs for s in ("support", "other")]
    for key, previous in prior_values.items():
        if previous.intersection(normalize(r[key]) for r in flattened):
            raise ValueError(f"historical overlap on {key}")

    manifest = []
    for pair in pairs:
        views = []
        for side in ("support", "other"):
            row = pair[side]
            target_words = len(row["evidence"].split())
            # The wrong article is chosen by length only. Its published label plays no role.
            donors = [r for r in flattened if normalize(r["page"]) != normalize(row["page"])]
            donor = min(donors, key=lambda r: (
                abs(len(r["evidence"].split()) - target_words), rank("wrong-article", row["unique_id"], r["unique_id"])))
            views.append({"record": row["unique_id"], "label": row["label"], "placebo": donor["unique_id"],
                          "passage_words": target_words, "placebo_words": len(donor["evidence"].split())})
        manifest.append({"pair": pair["id"], "family": pair["family"], "views": views})
    return manifest, {r["unique_id"]: r for r in flattened}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    manifest, _ = prepare(args.source)
    write(manifest)
