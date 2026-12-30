# RAMS train candidate-span coverage — attempt 001

Status: **REGISTERED WIDTH-5 GATE FAIL; MODEL FIT NOT_RUN.** Train annotations only were read for this gate. Dev and test annotation fields remain unopened. No text, roles, document IDs, source URLs, row-level predictions, or examples are retained in this report.

## H / T / D / C / U

- **H:** The frozen width-1–5 within-sentence candidate set contains every train gold argument span required by the RAMS H1 task.
- **T:** Independently enumerate all inclusive contiguous spans of width 1–5 within each tokenized sentence, then compare train gold argument spans against that set.
- **D:** Pass requires 100% train gold-link coverage with zero malformed, out-of-range, cross-sentence, too-wide, or unexplained spans. If any link is missing, do not fit; archive the failure and inspect train-only span-width aggregates before a pre-fit amendment.
- **C:** An annotation may contain a span boundary that the paper's full-span candidate condition does not permit; model quality cannot recover a candidate omitted by construction. A broader candidate set could increase both compute and ambiguity.
- **U:** No development/test labels were inspected. Width distribution above 5 and compute growth under a larger cap were not yet measured at attempt 001.

## Outcome

The frozen generator creates **4,564,221** candidate spans over **7,329** train event rows (maximum **2,665** in one record). Only **16,303 / 17,026** gold links are representable: **95.7536%** coverage. The remaining **723** links are too wide for the cap. Cross-sentence, out-of-range, malformed, and unexplained-uncovered links are all zero. Because the registered gate required 100% training coverage, H1 training was not run. This is a task candidate-input failure, not H1 FAIL, an architecture result, or evidence about dev/test coverage.

The failed width-5 task condition is preserved; it is not silently replaced. A separate train-only diagnostic may characterize span widths and candidate-count cost to decide whether any broader fixed cap can be justified before fitting. No development/test annotations may be used for that choice.

## Reproduction and provenance

- Data: official RAMS 1.0c archive, SHA-256 `cbcbec6759d520afe565d065c8086925120a42609bd0ad8ed7f49f0ccd68b54`, used outside Git.
- Command: `python scripts/audit_rams_train_candidate_coverage.py /path/to/RAMS_1.0c.tar.gz`.
- Script SHA-256: `53f759da0a586504159f46168d3d6a3d1d9579144550a8172e540e193af48c4b`.
- Synthetic audit fixture: `python scripts/audit_rams_train_candidate_coverage.py --self-test` → PASS.
- Results were independently reproduced once; no train rows or gold labels are written to the repository.
