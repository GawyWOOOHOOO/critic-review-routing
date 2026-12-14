"""Reconstruct label-separated features from pinned, content-matched public scores."""
import hashlib
import io
import json
import math
import subprocess
import sys
import unicodedata
from collections import Counter
from pathlib import Path

import pyarrow.parquet as pq

from replay import HERE, ROOT, dump, load

EXPECTED = {"Math": 183, "Precise IF": 160}
SKY_SYSTEM = (
    "<|start_header_id|>system<|end_header_id|>\n\n"
    "Cutting Knowledge Date: December 2023\nToday Date: 26 Jul 2024\n\n"
    "<|eot_id|><|start_header_id|>user<|end_header_id|>\n\n"
)
SKY_ASSISTANT = "<|eot_id|><|start_header_id|>assistant<|end_header_id|>\n\n"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def normalized_prompt(value):
    return " ".join(unicodedata.normalize("NFKC", value).casefold().split())


def read_source(cache, key, source):
    path = cache / key
    if not path.exists():
        subprocess.run(["curl", "-fsSL", "--retry", "2", "--max-time", "150",
                        source["url"], "-o", str(path)], check=True)
    raw = path.read_bytes()
    if sha(raw) != source["sha256"]:
        raise ValueError(f"Pinned source digest mismatch ({key})")
    return raw


def agrees(model, text, prompt, response):
    if model == "S":
        return text == SKY_SYSTEM + prompt.strip() + SKY_ASSISTANT + response.strip() + "<|eot_id|>"
    if not text.startswith("[INST] ") or not text.endswith("</s>"):
        return False
    body = text[len("[INST] "):-len("</s>")]
    return any(body[:index].strip() == prompt.strip() and
               body[index + len("[/INST]"):].strip() == response.strip()
               for index in range(len(body)) if body.startswith("[/INST]", index))


def main(cache):
    sources = load(ROOT / "sources.json")
    sources = {key: sources[key] for key in ("S", "E", "canonical")}
    sources["rb1"] = load(ROOT / "studies/transfer/sources.json")["canon.parquet"]
    raw = {key: read_source(cache, key, source) for key, source in sources.items()}
    rows = pq.read_table(io.BytesIO(raw["canonical"]),
                         columns=["id", "subset", "prompt", "chosen", "rejected"]).to_pylist()
    old = pq.read_table(io.BytesIO(raw["rb1"]), columns=["prompt"]).column(0).to_pylist()
    old_rb1 = {normalized_prompt(prompt) for prompt in old}
    old_rb2 = {normalized_prompt(r["prompt"]) for r in rows if r["subset"] in ("Factuality", "Focus")}
    held = [row for row in rows if row["subset"] in EXPECTED]
    assert Counter(r["subset"] for r in held) == EXPECTED
    canon = {(r["subset"], str(r["id"])): r for r in held}
    assert len(canon) == len(held)
    held_counts = Counter(normalized_prompt(r["prompt"]) for r in held)
    model_scores = {}
    for model in ("S", "E"):
        parsed = json.loads(raw[model])
        validated = {}
        for task, item, texts, scores, n in zip(*(parsed[c] for c in
                ("subset", "id", "text", "scores", "num_correct")), strict=True):
            if task not in EXPECTED:
                continue
            row_key = (task, str(item))
            row = canon[row_key]
            options = row["chosen"] + row["rejected"]
            assert n == len(row["chosen"]) == 1 and len(options) == 4
            assert options[0].strip() not in {v.strip() for v in options[1:]}
            assert row_key not in validated and len(scores) == len(texts) == 4
            if not all(agrees(model, txt, row["prompt"], answer)
                       for txt, answer in zip(texts, options, strict=True)):
                raise ValueError(f"Canonical prompt or answer mismatch ({model}, {row_key})")
            vals = [float(v[0] if isinstance(v, list) and len(v) == 1 else v) for v in scores]
            assert all(math.isfinite(v) for v in vals)
            validated[row_key] = vals
        assert validated.keys() == canon.keys()
        model_scores[model] = validated
    features, labels, exclusions = {}, {}, {}
    for row_key, row in canon.items():
        task, item = row_key
        blind_key = task + "|" + sha(f"fresh-deferral-id|{task}|{item}".encode())
        prompt = normalized_prompt(row["prompt"])
        reasons = [reason for include, reason in (
            (prompt in old_rb1, "RB1 prompt overlap"), (prompt in old_rb2, "RB2 development overlap"),
            (held_counts[prompt] > 1, "duplicate held-out prompt")) if include]
        if reasons:
            exclusions[blind_key] = reasons
            continue
        perm = sorted(range(4), key=lambda i: sha(f"fresh-deferral-perm|{blind_key}|{i}".encode()))
        features[blind_key] = {m: [model_scores[m][row_key][i] for i in perm] for m in ("S", "E")}
        labels[blind_key] = perm.index(0)
    audit = dict(sources=sources, verified_per_model=EXPECTED, excluded=exclusions,
                 kept=dict(Counter(k.split("|")[0] for k in features)), prior_rb1_rows=len(old),
                 distinct_rb1_prompts=len(old_rb1), distinct_rb2_dev_prompts=len(old_rb2),
                 rows_with_duplicate_rejected_options=sum(
                     len({v.strip() for v in r["rejected"]}) < 3 for r in held))
    for filename, value in (("scores.json", features), ("key.json", labels), ("identity.json", audit)):
        (HERE / filename).write_text(dump(value))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
