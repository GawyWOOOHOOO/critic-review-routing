# What happens after an error is sent to review?

The existing confidence queue located 23 base-model errors in 62 review slots. Finding an error in a queue and correcting it are separate outcomes. This retrospective extension reuses the exact same queue and lets a second reward model make the final decision on the selected pairs. Skywork keeps its decisions on all other pairs.

| Decision maker on queued pairs | Fixed base errors | Introduced errors | Final errors across 319 |
| --- | ---: | ---: | ---: |
| Keep Skywork | 0 | 0 | 42 |
| Eurus | 6 | 25 | 61 |
| Pythia | 2 | 31 | 71 |

On these four related LLMBar subsets, replacing the base decision in the confidence queue made outcomes worse with either reviewer. The result concerns unconditional delegation to these two models; a trained arbitration policy, human reviewers, new model families, and unrelated tasks remain untested. The archive contained all model scores already. The counts give no measured live cost or latency. These reused panels are exploratory, not fresh confirmation.

Sorting uses only absolute base-score margin and the released deterministic tie-break. Each subset has a separate floor(20%) budget. The evaluator uses the archive's benchmark-preferred side only to grade decisions. A base tie is an error, following the original benchmark; a reviewer tie retains the base decision. The per-subset file includes all changes and tie counts.

From this directory run `python3 -m unittest -v test_replay` and `python3 replay.py`. Only the Python standard library and the repository's pinned score archive are needed. The tests cross-check the four selected error counts against the earlier release. This follow-up was implemented and evaluated with AI assistance.
