"""Score fresh claims with matching, missing, and wrong-article evidence."""

import argparse
from hashlib import sha256
from importlib.metadata import version
import json
from pathlib import Path

from prepare import STUDY, prepare
from infer import score
from revision_pairs import write


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("source", "snapshot", "output"):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    manifest, records = prepare(args.source)
    if manifest != json.loads((STUDY / "selection.json").read_text()):
        raise ValueError("fresh source views do not match frozen manifest")

    import mlx.core as mx
    import mlx_lm

    if (version("mlx"), version("mlx-lm")) != ("0.31.0", "0.31.1"):
        raise RuntimeError("unexpected MLX runtime")
    for line in (STUDY.parent / "evidence-revision-pairs" / "model.sha256").read_text().splitlines():
        expected, name = line.split(maxsplit=1)
        if sha256((args.snapshot / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"wrong model artifact: {name}")
    mx.set_default_device(mx.gpu)
    model, tokenizer = mlx_lm.load(str(args.snapshot))
    archive = {}
    for i, pair in enumerate(manifest, 1):
        first, second = pair["views"]
        claim = records[first["record"]]["claim"].strip()
        if claim != records[second["record"]]["claim"].strip():
            raise ValueError("pair contains two different claims")
        blind = score(model, tokenizer, mx, claim, "")
        for view in pair["views"]:
            record = view["record"]
            archive[record] = {
                "blind": blind,
                "evidence": score(model, tokenizer, mx, claim, records[record]["evidence"]),
                "placebo": score(model, tokenizer, mx, claim, records[view["placebo"]]["evidence"]),
            }
        if i % 12 == 0:
            print(f"{i}/{len(manifest)} completed", flush=True)
    write(archive, args.output)


if __name__ == "__main__":
    main()
