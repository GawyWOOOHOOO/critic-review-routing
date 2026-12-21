"""Reproduce local inference with the frozen Qwen checkpoint."""
import argparse
from hashlib import sha256
from importlib.metadata import version
import json
from pathlib import Path

from revision_pairs import ORDER, ROOT, SYSTEM, load_pairs, write


def score(model, tokenizer, mx, claim, evidence):
    rows = []
    for order in (ORDER, ORDER[::-1]):
        prompt = tokenizer.apply_chat_template([
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": f"Claim: {claim}\nEvidence: {evidence}\nOrdered answer words: {', '.join(order)}"},
        ], tokenize=False, add_generation_prompt=True)
        encoded = tokenizer.encode(prompt, add_special_tokens=False)
        continuations = [tokenizer.encode(prompt + label, add_special_tokens=False) for label in order]
        if any(seq[:-1] != encoded or len(seq) != len(encoded) + 1 for seq in continuations):
            raise ValueError("answer labels do not have a one-token boundary")
        token_ids = [seq[-1] for seq in continuations]
        if len(set(token_ids)) != 3:
            raise ValueError("answer-token IDs are not unique")
        logits = model(mx.array([encoded]))[0, -1, :].astype(mx.float32)[mx.array(token_ids)].tolist()
        rows.append(dict(zip(order, logits)))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    import mlx.core as mx
    import mlx_lm

    if (version("mlx"), version("mlx-lm")) != ("0.31.0", "0.31.1"):
        raise RuntimeError("unexpected MLX runtime")
    for line in (ROOT / "model.sha256").read_text().splitlines():
        expected, file_name = line.split(maxsplit=1)
        if sha256((args.snapshot / file_name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"wrong model artifact: {file_name}")
    mx.set_default_device(mx.gpu)
    model, tokenizer = mlx_lm.load(str(args.snapshot))
    pairs = load_pairs(args.source)
    results = {}
    for i, pair in enumerate(pairs, start=1):
        claim = pair["claim"]
        data = {"blind": score(model, tokenizer, mx, claim, "")}
        for side in ("support", "other"):
            data[side] = score(model, tokenizer, mx, claim, pair[side]["evidence"])
        results[pair["id"]] = data
        if i % 12 == 0:
            print(f"{i}/{len(pairs)} completed", flush=True)
    write(results, args.output)


if __name__ == "__main__":
    main()
