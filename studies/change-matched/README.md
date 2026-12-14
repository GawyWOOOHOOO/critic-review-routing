# Match the number of decisions changed

Matching the number of decisions changed gives **identical decisions for confidence-first and frozen deferral** on the 343 already evaluated RewardBench 2 questions. The two policies change exactly the same 49 answers. At equal review slots, frozen deferral changes 19 additional answers, fixing five errors and introducing eight. Those extra changes account for all three additional errors in the original comparison.

| Task | Arm | Review slots | Changed | Fixed | Regressed | Wrong to wrong | Final errors |
|---|---|---:|---:|---:|---:|---:|---:|
| Math | Confidence-first | 36 | 26 | 8 | 8 | 10 | 68 |
| Math | Original frozen deferral | 36 | 36 | 11 | 13 | 12 | 70 |
| Math | Change-matched deferral | 26 | 26 | 8 | 8 | 10 | 68 |
| Precise IF | Confidence-first | 32 | 23 | 6 | 6 | 11 | 96 |
| Precise IF | Original frozen deferral | 32 | 32 | 8 | 9 | 15 | 97 |
| Precise IF | Change-matched deferral | 23 | 23 | 6 | 6 | 11 | 96 |

The frozen rule uses reviewer margin weight zero and ranks strict disagreements by the same Skywork confidence margin and hashed-ID tie order as confidence-first. A confidence prefix containing *T* disagreements therefore contains exactly the first *T* disagreements of the frozen rule. This identity held for all 345 task-specific quotas including zero and full coverage. The matched arm takes the first *T* changes from the frozen queue. A shortage cannot occur because confidence derives *T* from the same universe of eligible changes. The seven Skywork top-score ties in Precise IF count as base errors. A strict Eurus top score can change an undecided base answer. A Eurus top-score tie would retain the base answer. There were no Eurus top-score ties on either task.

On Math, confidence and the original rule share 26 of 46 distinct review items, with 10 unique to each queue. All 10 confidence-only reviews retain the base. The 10 changes unique to the original rule fix three, regress five, and move two wrong answers to different wrong answers. On Precise IF, the two policies share 23 of 41 distinct review items, with nine unique to each queue. All nine confidence-only reviews retain the base. The nine original-rule-only changes fix two, regress three, and move four wrong answers to different wrong answers. The exact item IDs, queue orders and all pairwise set overlaps are in the results.

## Uniform changes at the matched count

Select a uniformly random subset without replacement from the 70 Math or 77 Precise IF disagreements that can change the base decision. Each subset has the corresponding confidence count. Counting subsets by numbers of fixes, regressions and wrong-to-wrong changes gives the exact expectation and directional probabilities below. Outcomes are used to count the random subsets after selection is defined.

| Task | Changes | Expected fixes | Expected regressions | Expected final errors | Improves vs base | Ties base | Worsens vs base |
|---|---:|---:|---:|---:|---:|---:|---:|
| Math | 26 | 7.80 | 11.89 | 72.09 | 9.43% | 5.76% | 84.81% |
| Precise IF | 23 | 5.08 | 7.77 | 98.69 | 14.28% | 8.88% | 76.84% |

Both matched selectors tie the base and have fewer observed errors than the uniform expectation. The probabilities describe randomness in selecting from these fixed, scored disagreements. They are not confidence intervals or evidence about a future deployment.

This is a post-hoc identity check on the same questions as the original study. The fixed-slot loss comes from the additional changes chosen by this rule in these panels. The comparison cannot separate a general effect of changing more answers from the quality of those specific marginal choices, or distinguish two competing rankings at equal change count. A matched change budget may use fewer final delegation slots. The replay uses both models' full released score vectors and measures no reduction in actual critic calls, cost or latency.

## Reproduce

From the repository root, run the following with Python 3. The replay checks the local source digests, ID and score/key alignment, frozen ranking and original 20% outcomes. It selects all queues from scores before reading the key and never ranks by gold. An independent stable-partition implementation must agree with the original selector. Exact fractions, subset counts and distinct item overlap are saved in the results.

```sh
PYTHONDONTWRITEBYTECODE=1 python3 studies/fresh-deferral/verify.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s studies/change-matched
PYTHONDONTWRITEBYTECODE=1 python3 studies/change-matched/control.py | cmp - studies/change-matched/results.json
```
