# RAMS cap-16 train candidate coverage — attempt 002

Status: **PASS preregistered ≥99.5% train coverage gate; no model fit.** Only train records and train gold-link spans were read. Dev/test annotation fields remain unopened.

## H / T / D / C / U

- **H:** The amended within-sentence width-1–16 candidate generator covers at least 99.5% of train gold links and has manageable candidate count for the registered CPU cap.
- **T:** Independently enumerate all inclusive contiguous spans of width 1–16 per sentence and compare with train gold argument spans. Compare raw candidate count/coverage with the separate width-histogram calculation.
- **D:** Pass if train coverage ≥99.5%, no malformed/cross-sentence/out-of-range link exists, and total raw candidate count equals the width-analysis count. This gate does not constitute H1 evidence.
- **C:** Candidate span count is not the number of event-role candidate pairs or actual runtime; ontology role multiplicity and feature/encoder batching can dominate. Longer role spans may be harder and less predictable.
- **U:** No role strings, dev/test annotations, model outputs, row IDs or source text are retained. Width>16 links remain outside the model candidate set and will count as misses in the primary all-link score.

## Result

`PASS_WIDTH16_TRAIN_COVERAGE_GATE`. The direct span enumerator covers **16,998/17,026** train links (**99.8355%**), with **28** links too wide. Cross-sentence, out-of-range, malformed and unexplained misses are all zero. It creates **11,688,403** candidate spans (maximum **8,098** per event row), exactly matching the width-16 count from the separately implemented train width-distribution formula. This is 2.56× the width-5 span count and remains under the amendment's threefold cap.

## Reproduction

- Data: official RAMS 1.0c archive, SHA-256 `cbcbec6759d520afe565d065c8086925120a42609bd0ad8ed7f49f0ccd68b54`.
- Command: `python scripts/audit_rams_train_candidate_coverage.py /path/to/RAMS_1.0c.tar.gz --max-width 16`.
- Script synthetic fixture: `python scripts/audit_rams_train_candidate_coverage.py --self-test` → PASS.
- This is a fit-input gate only; H1/H2/H3 remain NOT_RUN.
