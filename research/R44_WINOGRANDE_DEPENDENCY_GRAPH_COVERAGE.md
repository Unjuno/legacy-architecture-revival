# R44 WinoGrande train-only dependency-graph coverage

Status: **PREREGISTERED TRAIN-ONLY REPRESENTATION FEASIBILITY; NO LABEL/DEV/TEST ACCESS.** R43 established exact surface anchoring, but did not test whether the blank and option mentions are connected by a syntactic graph. This audit uses the pinned spaCy 3.8.0 / `en_core_web_sm` 3.8.0 CPU parser on the original underscore sentence, without replacing the blank, and only reads `sentence`, `option1`, and `option2` for analysis. The inline `answer` field is ignored; no separate labels are requested.

## H/T/D/C/U

- **H:** The blank marker and both exact candidate-option mentions are usually connected in the parser's dependency tree, making a local syntax graph operationally possible for WinoGrande without an answer-specific reparse.
- **T:** Fetch only the official `train_debiased.jsonl` member with the R42 range helper. Parse original sentences containing `_` using the frozen CPU dependency parser. For each row, locate the blank token, exact option token spans, candidate span dependency heads, and shortest dependency-tree path from each candidate head to the blank. Save only aggregate counts/histograms, model identity/digest, timings for this audit (not model inference claims), and requested ranges. Persist no sentence, option, answer, or qID. No label file, dev, or test payload.
- **D:** Coverage PASS if at least 95% of rows contain exactly one parsed blank token attached to a valid dependency tree, and at least 80% of rows have dependency paths from the blank to both option mention heads. If not, the direct syntax graph requires redesign (for example candidate-filled graph variants) or the FAUSTUS mapping is parked. This feasibility threshold is separate from any prediction/accuracy gate.
- **C:** A dependency path is not semantic coreference, a valid PropBank role, a source-grounded KODIAK path, or evidence that marker passing chooses the correct answer. `en_core_web_sm` is a small general parser and has no SRL model. The candidate mentions may be ambiguous or have incorrect head links. R43 exact token matching can miss inflections/aliases; this audit does not add those.
- **U:** Parser behavior on underscores and unusual punctuation; whether both candidate mention heads connect via useful path types; model domain coverage and training overlap; and how syntax/SRL edges should map to the historical marker graph without inventing new primitive relations.

## Procedure and boundary

Runner: `scripts/audit_winogrande_dependency_coverage.py`. Use the R42-pinned archive size/ETag and request only `train_debiased.jsonl`; ignore labels. Model identity is checked by metadata-only artifact hashing, then the parser is imported intentionally for this offline representation audit. The plan/script must be committed before parsing train rows. Record exact request ranges and aggregate-only outputs. Do not inspect or print examples. This is not a benchmark run and does not measure a serving path.

## Interpretation

A PASS advances only a syntax-graph design. It does not resolve semantic-role coverage or the absence of gold graph/path labels. Before dev access, freeze how candidate nodes, blank-slot nodes, dependency edges, PropBank/SRL edges, external knowledge edges, marker sources, and answer scoring correspond to Fähndrich et al.'s WSC implementation; add a human-audited train-only graph sample without retaining copyrighted text; then establish an adequate lightweight baseline and full runtime/dependency plan.
