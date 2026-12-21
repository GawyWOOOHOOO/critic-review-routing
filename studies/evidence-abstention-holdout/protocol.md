# Fresh evidence-veto holdout

## Question and acceptance criterion

Can a small critic make useful corrections by abstaining whenever an unrelated passage supports the same change? Test whether this reduces errors relative to keeping the base when a new error costs twice as much as a repair. The primary criterion requires positive utility and strict improvement over **both** same-count confidence controls in **each** contrast family. Report all outcomes and counts. A pass would apply to this checkpoint, interface and balanced benchmark sample.

## Input and comparison contract

Use the same pinned, public VitaminC test source and tokenizer, four-bit Qwen, two answer orders and prompts as the [paired-evidence study](../evidence-revision-pairs/README.md). Select 24 support/refute and 24 support/insufficient-evidence pairs. Exclude all 144 views from the two earlier VitaminC probes by normalized page, claim, evidence, case, revision, and record ID. Reuse the prior hash-ordered selector. Verify disjointness before scoring. Each of 48 claims is presented with two real source evidence versions. For each evidence version, use an unrelated passage from a different sampled article, selected with minimum distance in word count and a stable hash tie-break. Excerpt word count is a matching proxy and may differ at the token level; the donor can coincidentally contain related information.

Base decision uses the mean aligned scores without evidence. The evidence critic proposes a strict change only if the same different label wins both answer orders on the relevant passage. The evidence-veto policy accepts that proposal only if it ceases to be the strict winner in at least one order under the unrelated passage. The policy is free to accept none. This checks passage dependence, which can reflect topical wording or spurious features as well as actual evidence.

Compare:

- Keeping the closed-book base on every view.
- Taking the lowest base margin first, from the same eligible proposals, at exactly the evidence-veto intervention count per family.
- Taking the largest worst-order critic margin first, on that same proposal pool and count.
- Accepting all eligible proposals, as an unmatched diagnostic.

The two confidence controls ignore the unrelated-passage score. We compute all scores in a shared replay. Equal interventions do not establish equal deployment cost. Same-case ties break by source ID hash. Positive utility is repairs minus twice new errors; wrong-to-wrong has zero utility. Report per-family decisions, and descriptive totals across the two balanced families. The independent testing unit is a paired claim/article; rows are two views, so pooled rates are descriptive. No pretraining-exposure, live retrieval, production harm or cross-model claim is made. Freeze this protocol and the exact sample before opening fresh model output.
