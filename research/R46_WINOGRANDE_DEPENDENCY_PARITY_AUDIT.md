# R46 WinoGrande dependency-metric parity audit

Status: **PREREGISTERED TRAIN-ONLY IMPLEMENTATION AUDIT.** R44's frozen failure and R45's descriptive output are preserved. This audit resolves their apparent disagreement without labels, dev/test data, threshold changes, or row-level output.

## H/T/D/C/U

- **H:** R44's 7,167 both-option path count on 7,241 one-root documents and R45's lower all-row count arise from a code-path or population mismatch that can be localized by recomputing both methods on identical rows.
- **T:** Fetch only official `train_debiased.jsonl`; ignore the inline answer and separate label file. Parse original sentences with the frozen spaCy 3.8.0 / `en_core_web_sm` 3.8.0 model. On each row calculate: (a) the exact R44 method (`words`, `span_token_indices`, `span_head`, `tree_distance`) and its one-root eligibility; (b) the exact R45 raw-offset method (`exact_raw_spans`, `overlap_tokens`, `span_head`, `tree_distance`). Aggregate parity/equality and disagreement categories for all rows and the one-root subset. Additional diagnostics count per-option candidate spans and heads, token-index sets, and path distances only as equality/category counts. Never retain or print row IDs, text, or row-level booleans.
- **D:** Implementation parity is resolved only if the R44 method reproduces its archived 7,241 eligible / 7,167 both / 72 one / 2 neither counts, and method comparisons expose a complete aggregate accounting of differences. If archived R44 cannot be reproduced, classify R44 as unreproducible pending a separate correction; do not overwrite it. R46 has no representation adequacy or prediction threshold.
- **C:** Equal path counts do not validate syntax quality, semantic roles, marker passing, answer accuracy, or graph usefulness. A difference may reflect duplicate mentions or head selection, not parser error.
- **U:** Candidate strings that occur multiple times, tokenizer normalization, punctuation overlap, sentence boundaries, and whether the two scripts' span heads agree. Only aggregate counts can identify the implementation mechanism; any need for record-level diagnosis requires a separately reviewed privacy/data plan.

## Reproducibility boundary

Runner: `scripts/audit_winogrande_dependency_parity.py`. Commit this plan and runner before fetching/parsing train data. Verify source member digest and parser/model pins; emit aggregate-only profile, source ranges, hashes and environment metadata. No dev/test bytes, labels, predictions or raw text are permitted. This audit only diagnoses implementation parity; do not change R44/R45 artifacts or use evaluation data.
