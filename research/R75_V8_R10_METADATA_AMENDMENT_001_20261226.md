# R75 v8 r10 metadata amendment001

The current r9 registry gate exposed a deterministic metadata inconsistency on the single authored replacement L020-D: the text lists placeholder `{a}` before `{b}`, but `surface_argument_order` remains `['b','a']` from its r8 parent. R10 is an additive draft successor that changes the L020-D template record only by setting this metadata field to `['a','b']`. Top-level parent/builder/decision provenance fields are updated; the sentence, label, roles, truth condition, trigger inventory, splits, generator and thresholds are unchanged. The original r9 candidate and its failed gate archive remain untouched.

This correction is a mechanical declaration of text order, not a semantic or trigger judgment. It does not complete the required 140 independent semantic reviews, 140 trigger/tag reviews, or 66 cross-split overlap adjudications. All r10 review workbooks must be regenerated and reviewed against the exact r10 candidate hash from scratch. R10 remains `DRAFT_REQUIRES_INDEPENDENT_HUMAN_REVIEW`; no data generation or model run is authorized.

## H/T/D/C/U

- **H:** Correcting only L020-D's surface argument order removes that validator error without changing sentence meaning or the research task.
- **T:** Derive r10 from exact r9, assert one and only one semantic difference (`surface_argument_order`), run the existing registry validator and worksheet intake checks, and independently compare r9/r10 JSON apart from lineage metadata fields.
- **D:** Pass the amendment's mechanical claim only if the L020-D order error disappears and all other errors are unchanged except candidate hash/lineage metadata. The overall R75 gate must remain closed until independent review is complete.
- **C:** The new wording may still be semantically ambiguous or trigger-biased; the metadata may not capture all linguistic forms; a parser's token order check is not a human entailment judgment.
- **U:** This is deterministic metadata validation with no model or data sampling. It establishes neither human acceptability nor downstream accuracy.
