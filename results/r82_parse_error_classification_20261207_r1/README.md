# R82 B/seed-17 parser-error classification — post-hoc attempt 001

Status: **EXPLORATORY ARCHIVE DIAGNOSTIC / DEVELOPMENT SPLIT CLOSED TO TUNING** (2026-12-07).

## H / T / D / C / U

- **H:** Most invalid typed-record outputs in the already completed R82 B17 development run may fail at the compiler's pair-order or query/evidence constraints rather than at tokenizer round-trip.
- **T:** Count exact saved `record_parse_status` and `record_parse_error` values by prediction kind and the two registered novelty strata. Read only the archived B17 prediction JSONL.
- **D:** Report exact row counts. Do not change predictions, re-run the parser or executor, estimate repair gains, change criteria, or select a new model based on this open split.
- **C:** These failures remain failures under the frozen strict compiler. A deterministic parser contract may expose a brittle mismatch between generated serialization and the fixed schema order; other errors directly violate query/evidence or alias/value constraints.
- **U:** This is a post-hoc count of failure labels, not causal localization of training behavior or evidence that sorting/reformatting would preserve the intended semantics. It cannot reverse the registered `FAIL_ADEQUACY` gate and cannot be used for tuning or confirmation.

## Result

The saved B17 file contains 825 prediction rows, of which 253 have a non-`valid` record parse status. Every one of those 253 rows is a QE. The frozen parser categorized them as:

- **220:** `pairs must follow network schema order`
- **25:** `QE requires one query disjoint from evidence`
- **8:** `invalid or duplicate alias/value pair`

The counts are preserved by alias-novelty × template-novelty cell in `parse_error_counts.json`. They add detail to the already recorded 253/800 QE compiler failures; they do not change the validity numerator, answer accuracy, or outcome. No corrected record was synthesized or evaluated.

The read-only analyzer uses only the archived prediction file; its SHA-256 is `a906ea44ac41407d704dbd5a1453f9ab00c727ca2ce3cc88be335a240604309e`. This is not a preregistered confirmatory test. The R82 attempt remains `FAIL_ADEQUACY`, H1 confirmation `NOT_RUN`, H2/H3 `NOT_TESTED`; the development set remains closed to all tuning and confirmation.

## Reproduction

```bash
python scripts/analyze_r82_development_parse_errors.py \
  results/r82_typed_ir_development_20261206_attempt002/B_typed_ir_seed17/predictions.jsonl \
  > results/r82_parse_error_classification_20261207_r1/parse_error_counts.json
```

Python standard library only. `SHA256SUMS` binds the report, summary, and analyzer source hash is recorded in the summary.
