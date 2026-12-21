# Abstaining on different-article evidence did not beat the base

On 96 fresh VitaminC views from 48 claim/article pairs, the frozen veto accepted 22 changes. It repaired 12 errors, introduced eight, and changed two wrong answers to other wrong answers. Total errors fell from 56 to 52, but the veto scored **−4 utility** at the prespecified two-to-one cost for new errors. Keeping the base scored zero. Neither family met the frozen success criterion.

| Evidence contrast | Policy | Changes | Repairs | New errors | Wrong to wrong | Final errors | Utility |
|---|---|---:|---:|---:|---:|---:|---:|
| Support vs. refute | Keep base | 0 | 0 | 0 | 0 | 27 | 0 |
| Support vs. refute | Evidence veto | 10 | 6 | 3 | 1 | 24 | 0 |
| Support vs. refute | Lowest base confidence | 10 | 7 | 2 | 1 | 22 | +3 |
| Support vs. refute | Highest critic confidence | 10 | 7 | 3 | 0 | 23 | +1 |
| Support vs. insufficient evidence | Keep base | 0 | 0 | 0 | 0 | 29 | 0 |
| Support vs. insufficient evidence | Evidence veto | 12 | 6 | 5 | 1 | 28 | −4 |
| Support vs. insufficient evidence | Lowest base confidence | 12 | 4 | 6 | 2 | 31 | −8 |
| Support vs. insufficient evidence | Highest critic confidence | 12 | 4 | 7 | 1 | 32 | −10 |

The veto rejected ten of 32 eligible changes. On refutation pairs it rejected three repairs and one harmful change. On insufficient-evidence pairs it kept all six eligible repairs and rejected three harmful and three wrong-to-wrong changes. Pooled utility was −4 for the veto, −5 for the lowest-base-confidence ranking, −9 for the highest-critic-confidence ranking, and −9 for adopting all eligible proposals. The pooled edge over confidence hides the reversal across the two families. These diagnostics use the frozen decisions after scoring.

## Scope and verification

The 96 views do not overlap the 144 previously scored views on six identity checks, including article, claim, evidence and revision. The placebo comes from a different article and was chosen by closest word count. Seventy assignments match exactly in word count and 89 are within two words. The maximum gap is 36 words and the 96 assignments use 66 distinct placebo records. Being from another article does not guarantee the passage is semantically unrelated.

The single checkpoint used four-bit Qwen2.5-Coder-1.5B-Instruct with two answer orders. Four matching-passage and four placebo forwards plus two shared closed-book forwards per claim total 480 forwards. The controls use the same eligible proposals and the veto's observed intervention count in each family. They ignore the placebo score. Equal intervention counts do not imply equal deployment cost. The benchmark provides human-labeled reference judgments, and the analysis unit is the claim/article pair. The balanced sample, reused donors and unknown pretraining exposure limit the result to a descriptive benchmark comparison.

Sibo Tao requested the fresh comparison against keeping the base and confidence. AI assistance designed the veto, implemented the experiment, ran it and verified the artifacts. [Public source and license](https://huggingface.co/datasets/tals/vitaminc/tree/be6febb761b0b2807687e61e0b5282e459df2fa0) · [Benchmark paper](https://aclanthology.org/2021.naacl-main.52/)

## Reproduce

The [protocol](protocol.md) froze at `f2fb716`. From this directory, set the pinned `source` and local `snapshot` per the [paired-evidence study](../evidence-revision-pairs/README.md).

Two Apple M5 inference runs produced byte-identical logits. An independent review regenerated the frozen sample and reconstructed every policy selection and count directly from the archived logits and source labels.

```bash
shasum -a 256 -c frozen.sha256
shasum -a 256 -c results.sha256
python3 -m unittest -v
python3 prepare.py "$source" | cmp - selection.json
python3 evaluate.py logits.json | cmp - results.json
env VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1 \
    uv run --offline --no-project --python 3.12 \
    --with-requirements ../evidence-revision-pairs/inference-requirements.txt \
    python run_inference.py "$source" "$snapshot" /tmp/abstention-rerun.json
cmp /tmp/abstention-rerun.json logits.json
```
