# When does a critic earn its review slots?

## Same claim, different evidence

On 48 matched Wikipedia revision pairs, the critic ranked supporting evidence higher in 41. It got both labels right in five pairs and never correctly identified any of the 24 insufficient-evidence versions. At the same number of accepted claims, it beat closed-book confidence in both groups, but lost to keeping all claims unaccepted on refutations and to lexical overlap on insufficient evidence. [Frozen protocol, results, and reproduction](studies/evidence-revision-pairs/README.md)

On 48 further article-disjoint pairs, a different-article placebo veto selected 22 proposed corrections, fixed 12 errors and introduced eight. It failed to beat keeping the base and both matched-confidence controls under the frozen harm-weighted criterion. Whether it helped relative to confidence depended on the kind of evidence. [Fresh abstention evaluation](studies/evidence-abstention-holdout/README.md)

## When supplied evidence is insufficient

At four adoptions per panel, passage ranking tied closed-book confidence on one panel of constructed edits and improved on the other, with pooled utility of −1 versus −4. On human-annotated VitaminC claims it lost on one panel and tied on the other (−13 versus −10 pooled). Neither probe met its prespecified success criterion. The direct passage reader abstained on zero of the 16 insufficient-evidence cases in each probe. [Methods, limitations and aggregate counts](studies/evidence-and-abstention/README.md)

## Fixed-budget critic routing

A previous result suggested that an external critic helped catch factual errors and hurt review of off-topic answers. **None of eight new base–critic pairings reproduced both directions.** Holding the critic fixed gave the cleanest counterexample. On Focus, using Eurus to route reviews cost ten detections with Skywork as the base but gained 30 with Qwen. That 40-detection difference had a paired 95% item-bootstrap interval of 25 to 56.

The practical question is how to spend a fixed review budget. One policy reviews the examples where the base model’s top two answers score closest together. The other moves disagreements with a second model to the front of that queue. A gain of +11 means eleven more errors reached review at the same number of slots.

Each entry below is the change in the number of base errors found when critic disagreement gets first priority over the smallest base score gaps. Each policy reviews the same 95 of 475 Factuality examples or 99 of 495 Focus examples. Column pairs give Factuality / Focus results. The original anchor is bold. The other eight pairings were frozen before accessing their scores.

| Base model | Eurus 7B | Skywork Llama sibling | OpenAssistant Pythia |
|---|---:|---:|---:|
| Skywork Llama 3.1 8B | **+11 / −10** | +6 / 0 | −6 / −6 |
| CIR-AMS Qwen2 7B | +8 / +30 | +7 / +46 | −10 / −14 |
| Ray2333 Gemma2 2B | +9 / +8 | +16 / +40 | −2 / −14 |

**Which errors enter and leave the queue?** On Focus, confidence already caught 17 of Skywork’s 21 errors. Outside the lowest-margin fifth, Eurus dissented on zero of four remaining errors and on 72 of 392 correct examples. Promoting its disagreements replaced 53 review slots, adding zero errors and removing ten. Qwen made 212 errors and confidence caught 48. Outside its lowest-margin fifth, Eurus dissented on 95 of 164 errors and 13 of 232 correct examples. Its 51 substitutions added 41 errors and removed 11. Base prevalence and margin quality both changed. More available headroom predicted a weakly larger gain in 13 of 18 within-critic comparisons, with counterexamples on both tasks.

**Critic accuracy and complementarity differ.** On Qwen/Focus, replacing Pythia with the Skywork critic improved yield by 60 errors at fixed review capacity (paired interval 44 to 76). The Skywork critic correctly resolved 191 of Qwen’s 212 errors, compared with 13 for Pythia. Higher standalone critic accuracy predicted weakly higher routing gains in 15 of 18 within-base comparisons. One reversal came on Skywork/Factuality. The sibling critic scored 331/475 correct versus Eurus’s 285/475, but shared 98 identical wrong decisions with its base versus 54 for Eurus and 60 for Pythia. It gained six detections versus Eurus’s eleven (difference five, interval −8 to 19). The sibling also shared the most unique wrong decisions on Focus (13 versus 12 and seven). The sibling-redundancy prediction held descriptively on both tasks. A single sibling pair cannot establish a family effect independent of training or model strength.

At 10% and 30% review, Eurus continued to lose detections on Skywork/Focus (−9 and −2) and gain on Qwen/Focus (+16 and +55). Some signs depended on budget, including Gemma/Pythia on Factuality (+2, −2, −2 at 10%, 20%, 30%). Confidence alone needs only base scores. Prioritizing dissent adds one critic evaluation per item; a matched-cost control can evaluate the same critic and discard its output. Model calls have unequal monetary and latency costs. No human reviewer participated. The intervals condition on the selected queues and treat examples as exchangeable. The models are purposively selected, the tasks are reused and the 36 contrasts are descriptive.

**Evidence.** The local freeze specifies four competing predictions. Numeric results include both margin strata, swaps, strict ties, headroom and uncertainty for all pairs. Scores from six public checkpoints were matched against the four ordered canonical responses on every example; duplicate published IDs are disambiguated by response hash. Routing receives randomized option positions and never reads the separate gold key. The original anchor counts reproduced exactly. [Pinned score release](https://huggingface.co/datasets/allenai/reward-bench-2-results/tree/b19c7033e964187d12e74a43a07f2d727a3d37e5/eval-set-scores) · [Benchmark construction and labels](https://huggingface.co/datasets/allenai/reward-bench-2/blob/7ff08853b0d5686e79b13fda8677024f566a104a/README.md)

**Reproduce.** Run `python3 verify.py` offline with Python 3.11 and NumPy 2.4.4. To regenerate the numeric evidence use `python3 acquire.py` (PyArrow 26.0.1 and curl), then `python3 analyze.py` and `python3 verify.py`. Score snapshots, a separate key, source hashes, primary and sensitivity outputs, all paired contrasts, and the prespecified protocol are included.

## Transfer to unseen tasks

A [second study](studies/transfer/README.md) tested whether critic dissent identified missed errors on new tasks. On instruction following it caught 9 of 10 errors versus 7 at the same 20 review slots. On Python it caught 7 of 7 versus 6 at 32 slots, a difference consistent with shuffling dissent within confidence bands. Only the first task met the prespecified evidence criterion. On four additional held-back instruction subsets, confidence found 23 of 42 errors in 62 slots. Eurus disagreement found eight. Confidence left room for improvement on every subset, yet prioritizing dissent hurt on all four. The paired math records failed an answer-text alignment check and were excluded.

## What happens when the critic makes the final decision?

On 343 previously unused math and instruction-following questions, both policies delegated 68 reviews. Confidence-first finished with 164 errors. Giving disagreements priority finished with 167. The extra interventions fixed five answers and broke eight. [Frozen protocol, per-task results and offline reproduction](studies/fresh-deferral/README.md)

A follow-up on those same questions matched the number of answers actually changed. Both policies changed **the same 49 answers**, fixed 14, and broke 14. The development-selected rule sorted disagreements by the same confidence score as the baseline, so matching change count made their rankings identical. The other 19 interventions explained the entire difference in final errors. This replay used archived scores and did not measure online reviewer cost. [Matched-change control and verification](studies/change-matched/README.md)

## Contributions

Sibo Tao asked whether the initial Factuality and Focus result held across additional model pairs and requested a test of why it changed. AI assistance was used to specify the comparisons, implement and run the analysis, verify the queue counts, and draft the report.

[Fallible second-judge replay](studies/second-judge/README.md) follows the same confidence queue through the final decision and measures both corrections and newly introduced errors.
