# Evidence sensitivity and abstention on the same claim

The tested Qwen critic ranked supporting evidence above the alternative in **41 of 48 matched pairs**. It classified both versions correctly in **5 of 48**, with no correct Unknown decisions on the 24 insufficient-evidence versions. Its acceptance policy missed the frozen success criterion. The contrast shows why a useful ranking can coexist with unreliable decisions about whether evidence justifies an answer.

| Contrast | Pairs | Supporting version ranked higher | Both labels correct | Other version correctly labeled | Evidence-present row accuracy | Same-claim closed-book row accuracy |
|---|---:|---:|---:|---:|---:|---:|
| Support vs. refute | 24 | 19 | 5 | 10/24 | 28/48 | 19/48 |
| Support vs. insufficient evidence | 24 | 22 | 0 | 0/24 | 17/48 | 19/48 |

The closed-book prompt produces one shared prediction for the two passages of a claim, so its exact-pair score is zero by construction. It remains a useful matched control for acceptance. Its support score is identical within each pair. There were no ties for the evidence-present support score. One unit is one claim, article and revision. The corpus authors supplied the human-annotated labels.

## Does the critic make defensible overrides?

The evidence policy accepts a claim only when Yes beats both alternatives in both answer orders. Each supported acceptance contributes +1. Each refuted or unresolved acceptance costs −2. The blind and lexical controls make the same number of acceptances as the evidence policy in each family. Keeping all claims unaccepted contributes zero. Costs are hypothetical, and the intervention is accepting a claim on this benchmark.

| Contrast | Evidence policy | Closed-book confidence | Lexical coverage | No adoptions |
|---|---|---|---|---|
| Support vs. refute | 17 supported and 12 refuted **(−7)** | 14 supported and 15 refuted (−16) | 16 supported and 13 refuted (−10) | 0 |
| Support vs. insufficient evidence | 17 supported and 6 unresolved **(+5)** | 12 supported and 11 unresolved (−10) | 18 supported and 5 unresolved (+8) | 0 |

The evidence policy beat matched closed-book confidence in both families. It still lost to declining all changes on the refutation pairs and lost to simple lexical coverage on the insufficient-evidence pairs. This model and prompt showed sensitivity to the evidence under controlled claim wording. They gave no reliable basis for leaving this gate in charge of acceptances.

## Scope and reproducibility

- The `09371a1` freeze selected 24 pairs per family before scoring and excluded all articles in the earlier 48-item external VitaminC probe. Each of the 48 source revisions and articles occurs once. Topic inclusion uses the article title. The content screen checks the title, claim and both passages, with length bounds for claim and passages. The model's pretraining exposure is unknown.
- Model, per-answer prompting, and scoring use the pinned local four-bit Qwen2.5-Coder-1.5B-Instruct checkpoint and the same two answer orders as the earlier VitaminC probe. Evidence-present calls include one supplied benchmark passage each. Each pair makes four evidence-present and two shared closed-book forwards, 288 forwards total. No retrieval, training, or human review is measured. Lexical coverage is a simple benchmark baseline. Equal adoption counts do not imply equal inference cost.
- The logit archive is keyed by pair ID. The frozen manifest maps each pair to its original source-record IDs. Replaying the source requires downloading VitaminC. No claim or excerpt text is copied into this study's artifacts. [Pinned CC BY-SA 3.0 data](https://huggingface.co/datasets/tals/vitaminc/tree/be6febb761b0b2807687e61e0b5282e459df2fa0) · [Benchmark paper](https://aclanthology.org/2021.naacl-main.52/)
- Sibo Tao requested the follow-on to the critic study. AI assistance designed the pair comparison, implemented it, ran inference and verified the report. Evaluation labels come from the released dataset.

From this study directory, set `source` to the pinned [test JSONL](https://huggingface.co/datasets/tals/vitaminc/resolve/be6febb761b0b2807687e61e0b5282e459df2fa0/test.jsonl):

```bash
shasum -a 256 -c frozen.sha256
shasum -a 256 -c results.sha256
python3 -m unittest -v
python3 revision_pairs.py manifest "$source" | cmp - selection.json
python3 revision_pairs.py results "$source" logits.json | cmp - results.json
```

To repeat inference, download the pinned [MLX Qwen2.5-Coder-1.5B-Instruct 4-bit snapshot](https://huggingface.co/mlx-community/Qwen2.5-Coder-1.5B-Instruct-4bit/tree/b3252a2f97102b1fb1571fec2c9b27219a8536be) and set `snapshot` to its local directory. The script checks the model and tokenizer file hashes before loading them. The offline command assumes Python 3.12 and the packages in `inference-requirements.txt` are already available in the `uv` cache. To populate that cache, run `uv run --no-project --python 3.12 --with-requirements inference-requirements.txt python -c 'import mlx.core, mlx_lm'` once with network access. Save each rerun to a new output path.

Two runs on Apple M5 with macOS 26.1, MLX 0.31.0 and MLX-LM 0.31.1 produced byte-identical logits. The source manifest and derived results also reproduced byte-for-byte. A separate reviewer reconstructed the aggregates from the source rows and saved logits.

```bash
env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 \
    TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1 \
    uv run --offline --no-project --python 3.12 --with-requirements inference-requirements.txt \
    python infer.py "$source" "$snapshot" /path/to/new-logits.json
cmp /path/to/new-logits.json logits.json
```
