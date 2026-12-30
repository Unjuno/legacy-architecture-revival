# R47 WinoGrande train-only span disagreement diagnostic

Status: **PREREGISTERED AGGREGATE-ONLY IMPLEMENTATION DIAGNOSTIC.** R44/R45 artifacts and decisions remain immutable. The R46 parity result showed identical R44/R45 spaCy-sequence span totals (18,498) but only 17,944 raw-character spans; this audit characterizes those differences without examples.

## H/T/D/C/U

- **H:** The raw-character vs. spaCy-token-sequence disagreement is concentrated in identifiable implementation strata such as option token length, repeated mentions, lexical-token-to-parser-token grouping, or punctuation/character-boundary overlap.
- **T:** Re-fetch only official `train_debiased.jsonl`, ignore answer fields and labels, parse with the frozen spaCy/model digests. For every option, compare R44 token-owner spans with R45 raw text spans, project both to parser-token sets and character intervals, and aggregate exact match, missing/excess, and overlap counts stratified by option lexical-token count, number of occurrences, owner-token multiplicity, and punctuation/whitespace boundary category. Save aggregate counters only; no text, IDs, substrings, or per-row records.
- **D:** Diagnostic is informative if aggregate strata account for the R46 554-occurrence difference and the 489 vs. 20 path asymmetry. If not, classify root cause as unresolved and redesign matching before any graph-feasibility rerun. No candidate gate or prediction outcome is defined.
- **C:** These strata can localize code behavior but cannot say which mentions are semantically correct, whether parser edges are useful, or whether marker passing answers correctly.
- **U:** Character offsets after spaCy tokenization, repeated option phrases, multiword spans, punctuation, apostrophes, and marker `_` handling; aggregate categories may still leave interactions unresolved.

## Procedure

Runner: `scripts/audit_winogrande_span_disagreement.py`. Commit runner and protocol before train parsing. Verify exact train member SHA256 and pinned spaCy/model versions/tree hash. Only aggregate output and exact source ranges may be retained. No labels, dev/test, predictions, or threshold changes. This does not by itself authorize dev access.
