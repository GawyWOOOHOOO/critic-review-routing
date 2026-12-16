# Supplied evidence did not reliably improve fixed-budget selection

Two December 16, 2026 probes asked whether supplied evidence helped a fixed local Qwen2.5-Coder-1.5B-Instruct checkpoint select defensible changes and abstain when evidence was insufficient. Each probe used two balanced 24-item panels and two answer orders. The primary budget was four adoptions per panel. A supported adoption earned +1, a refuted or unresolved adoption cost −2, and keeping all items unaccepted scored zero. Both protocols required positive utility and a strict improvement over closed-book ranking in each panel. Both missed that criterion. [Aggregate counts at budgets of four and eight](adoption.csv)

| Probe | Policy | Panel 1 utility | Panel 2 utility | Total utility |
| --- | --- | ---: | ---: | ---: |
| Constructed edits | Passage | +1 | −2 | −1 |
| Constructed edits | Closed-book confidence | +1 | −5 | −4 |
| VitaminC claims | Passage | −8 | −5 | −13 |
| VitaminC claims | Closed-book | −5 | −5 | −10 |
| VitaminC claims | Lexical overlap | −5 | −2 | −7 |

## Constructed edits

Two blinded AI source auditors agreed on the labels of all 48 newly constructed edits, including 16 underdetermined edits. Items within a source block share the same excerpt. The direct passage reader got 15 of 48 labels correct versus 13 for the closed-book classifier. Both chose Unknown on zero of 16 underdetermined cases. The passage reader would have adopted 29 edits, including 19 contradicted or underdetermined edits.

The passage role ranked by the minimum Yes margin across the two answer orders. The closed-book role used the mean. A post-hoc replay using either aggregation within each role produced the same top-four lists. Prompt wording and evidence availability still varied together.

## VitaminC claims

The 48 claims came from distinct articles in the released human-annotated real-revision test data, screened to entertainment and sports and balanced across the three labels. The study reused the released labels. Passage and closed-book roles used the same wording and minimum-margin ranking, varying only whether the evidence field was filled. This measured claim verification as a proxy for accepting a change. [VitaminC paper](https://aclanthology.org/2021.naacl-main.52/) · [Pinned dataset release, CC BY-SA 3.0](https://huggingface.co/datasets/tals/vitaminc/tree/be6febb761b0b2807687e61e0b5282e459df2fa0)

The direct passage reader got 15 of 48 labels correct and chose Unknown on zero of the 16 insufficient-evidence cases. The closed-book reader got 14 of 48 correct and chose Unknown on two of those 16. The direct passage reader would have accepted 30 claims, including 20 refuted or insufficiently supported claims.

## Scope and verification

These are descriptive results from small, balanced panels and one quantized checkpoint. Exposure to the underlying public source text is unknown. Equal adoption budgets held the number of accepted items fixed. Passage processing used more input tokens even though each arm ran 96 forwards in each probe.

Both protocols were frozen before scoring. The aggregate counts were extracted from the archived results after verifying the frozen and result checksums and reproducing the result JSON byte-for-byte from the saved logits and labels. The public CSV contains panel totals only.

Sibo Tao directed the research question. AI assistance contributed to study design, constructed cases, implementation, inference, verification, and reporting. Separate AI source auditors judged the constructed edits. VitaminC's authors and annotators supplied the original dataset and human labels.
