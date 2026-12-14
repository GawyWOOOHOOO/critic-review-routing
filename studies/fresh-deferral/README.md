# Does critic deferral transfer to new tasks?

At the same 68 review slots, giving Eurus disagreement priority corrected five more Skywork errors than reviewing by confidence alone. It also introduced eight more errors. The frozen rule finished with 167 errors across 343 questions, compared with 164 for confidence-based delegation and 164 for keeping Skywork throughout. The prespecified success criterion failed on both tasks.

| Task | Delegation policy | Review slots | Decisions changed | Fixes | Regressions | Final errors |
|---|---|---:|---:|---:|---:|---:|
| Math (183) | Keep Skywork | 0 | 0 | 0 | 0 | 68 |
| Math | Confidence first | 36 | 26 | 8 | 8 | 68 |
| Math | Frozen deferral | 36 | 36 | 11 | 13 | 70 |
| Math | Delegate all | 183 | 70 | 21 | 32 | 79 |
| Precise IF (160) | Keep Skywork | 0 | 0 | 0 | 0 | 96 |
| Precise IF | Confidence first | 32 | 23 | 6 | 6 | 96 |
| Precise IF | Frozen deferral | 32 | 32 | 8 | 9 | 97 |
| Precise IF | Delegate all | 160 | 77 | 17 | 26 | 105 |

Uniform random allocation of 36 and 32 slots produces 70.16 and 97.80 expected final errors, respectively, using each task's actual whole-panel fix and regression rates. At both 10% and 30% review, confidence delegation also finished with fewer errors than frozen deferral on each task. Confidence and deferral receive the same slot budget. Deferral changes more decisions because it prioritizes disagreement. Both policies are evaluated from the full released critic-score archive. The study does not measure live critic calls, latency, expense or human judgment.

The pooled accuracy difference for deferral was −0.875 percentage points relative to each primary comparator. The paired fixed-queue item bootstrap gave descriptive 95% ranges of [−4.37, +2.62] percentage points versus keep-base and [−2.92, +1.17] versus confidence delegation. These ranges condition on the observed queues. Two tasks from the same benchmark and one fixed model pair provide limited evidence about other tasks, evaluators or deployment behavior.

## Frozen development and row identity

The protocol was committed at `5b1fbe0`. Before fetching the held-out scores, the old Factuality and Focus panels selected reviewer margin weight zero (`14f2333`). The rule therefore prioritizes strict Eurus disagreements and uses low Skywork margin to order that group. All six candidate weights had negative pooled development net fixes. The selected weight had +9 net fixes on Factuality and −83 on Focus. That weak development result was retained without adding a new tuning round.

Both pinned score releases matched the complete canonical prompt and all four ordered answers for every item, preserving the official ordered slots in one Math item whose rejected answers contain duplicate text. No held-out prompt duplicated another held-out prompt or matched any normalized prompt from the two RB2 development tasks or all 2,985 rows of the prior RB1 source. Normalization covers Unicode NFKC, case, and whitespace. It does not rule out paraphrases, shared sources, or checkpoint training contamination. The policy receives pseudonymized score vectors with independently permuted answer positions. Only the evaluator reads the gold key. The tasks have paired model vectors over their native four-option response lists. [Pinned task release](https://huggingface.co/datasets/allenai/reward-bench-2/blob/7ff08853b0d5686e79b13fda8677024f566a104a/README.md) · [Pinned score release](https://huggingface.co/datasets/allenai/reward-bench-2-results/tree/b19c7033e964187d12e74a43a07f2d727a3d37e5/eval-set-scores)

## Reproduce

From this directory, run `python3 verify.py` to check the digests, rerun the released evaluation and audit all decision counts independently. To reacquire the pinned data, run `uv run --with pyarrow==26.0.1 python acquire.py /path/to/existing/cache` and rerun verification. The acquisition code verifies source hashes before reading. Release files contain numerical scores, a separate key, and provenance, with no copied prompt or answer text. AI assistance was used for the experiment, implementation, verification and reporting.
