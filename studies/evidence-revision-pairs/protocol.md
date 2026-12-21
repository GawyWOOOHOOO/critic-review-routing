# Same claim, changed evidence

## Question

Does a small critic change its judgment when the claim stays identical and a genuine Wikipedia revision changes what the evidence supports? The earlier VitaminC sample used different claims across the three labels. This follow-up holds claim wording and source article fixed.

## Frozen inputs

Use the author-released VitaminC test split at revision `be6febb761b0b2807687e61e0b5282e459df2fa0` and the checksum in `revision_pairs.py`. Use real revisions only, with no FEVER link. Within an exact stripped claim, normalized article, source case and numeric revision ID, pair a support passage with a differently worded refuting or insufficient-evidence passage. Require both passages and the claim to pass the entertainment/sports topic and content screen. Exclude all 48 prior external VitaminC article names by normalized SHA-256. Use lexical SHA-256 ordering, first choose 24 support/refute pairs, then 24 support/insufficient pairs. Enforce uniqueness of articles, claims, revision IDs, record IDs and normalized passages across all 48 pairs. A source pair and its two views are one experimental unit.

Run the same cached Qwen2.5-Coder-1.5B-Instruct four-bit checkpoint used in the earlier probe (`b3252a2f97102b1fb1571fec2c9b27219a8536be`). Ask for Yes, No, or Unknown in canonical order and reverse order using the original prompt. The input contains the claim and at most one evidence passage. The score archive retains the aligned logits and source-record IDs. The evaluator independently compares against released labels. Each pair uses four evidence-present forwards and two closed-book forwards shared by the two views. Content and answer-position effects cannot be completely disentangled using only two answer orders. This is a proxy for whether to accept a proposed claim, with balanced strata and benchmark-supplied evidence. It is not a live correction or retrieval test.

## Frozen outcomes

Primary outcome is the number of exactly correct pairs in each family (both sides must be classified correctly after averaging the two aligned score vectors). A deterministic closed-book prediction can never classify both members of an opposite-label pair. Report both families, per-row accuracy, other-side correct labels (No or Unknown), ties and directional discrimination: the fraction of pairs with a strictly greater minimum signed Yes margin on supporting evidence. Always report exact pair correctness alongside directional discrimination. Favoring a supported view by ranking alone does not imply appropriate abstention.

Secondary outcome is acceptance utility. Adopt only if Yes strictly wins both answer orders. An accepted support is +1, accepted refutation or unresolved claim is -2, refusal to adopt is zero. Compare against keeping all unaccepted (zero utility), and against ranking by a closed-book Yes margin or lexical claim coverage at the same number of adoptions within each family. Deterministically break score ties by hashed record ID. To support a policy improvement, evidence must have positive utility and strictly beat both matched controls in both families. Retain all outcomes, including misses of this bar. Summaries are descriptive for one pinned checkpoint and 48 held-back article groups. Do not draw estimates about naturally occurring prevalence from this balanced sample.

[Benchmark paper](https://aclanthology.org/2021.naacl-main.52/) · [Pinned dataset, CC BY-SA 3.0](https://huggingface.co/datasets/tals/vitaminc/tree/be6febb761b0b2807687e61e0b5282e459df2fa0)
