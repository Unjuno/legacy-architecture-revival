# R1 dynamic top-m promiscuity selection mechanics (registered before verification)

Status: **COMPLETED — MECHANICS PASS**. This is a deterministic mechanics check over caller-provided counts, not a corpus-selection, semantic, or efficiency experiment.

Primary source: Norvig (1989), “Marker Passing as a Weak Method for Text Inferencing,” DOI [10.1016/0364-0213(89)90024-4](https://doi.org/10.1016/0364-0213(89)90024-4), §8.3, printed p. 602; source audit: [`R1_ANTIPROMISCUITY_SOURCE_AUDIT.md`](R1_ANTIPROMISCUITY_SOURCE_AUDIT.md).

## H/T/D/C/U

- **H:** Given a representative-sample marker-count mapping and externally fixed `m`, a deterministic selector returns exactly the `min(m, number_of_concepts)` highest-count concepts. Equal counts are resolved reproducibly by ascending string form of concept ID.
- **T:** Hand-authored counts with unequal and tied values; check `m=0`, within-range `m`, overlarge `m`, invalid negative/non-integer `m`, and invalid negative/non-integer counts. Verify the selected set has the expected values. Feed the selected concept set into the already tested caller-input eligibility gate.
- **D:** PASS if every fixture has the exact expected set, ties are deterministic, and invalid inputs fail explicitly; otherwise FAIL. No accuracy or runtime threshold.
- **C:** The deterministic tie-break is a local reproducibility convention and is not attributed to Norvig. Counts and `m` are fixture inputs; no representative text sample or suitable `m` is identified here.
- **U:** Does not implement marker accumulation over text, representative-sample construction, class-policy completeness, parser/origin-role extraction, recall, threshold selection quality, runtime savings, or H1/H2/H3.

## Frozen procedure

Implement a pure selector `select_top_m_promiscuous(counts, m)` without altering marker propagation. Order by descending integer marker count, then ascending string form of the concept ID. Return at most `m` concepts; an oversized `m` selects all available concepts. Reject invalid counts and `m`. Run `python scripts/verify_faustus_antipromiscuity.py`, plus the existing minimal marker verifier. Preserve this plan and append the mechanical outcome; a later corpus-backed study must register sample construction and `m` selection before observing evaluation results.

## Result (2026-12-03)

Implemented in `experiments/faustus_minimal/antipromiscuity.py` and covered by `scripts/verify_faustus_antipromiscuity.py`. The exact-set fixtures passed for `m=0`, tied and untied counts, ordinary and overlarge `m`; negative/non-integer `m` and counts raise `ValueError`. Existing §8.3 eligibility cases and the Figure 8 minimal verifier also passed. `git diff --check` and Python byte-compilation passed. **PASS** for registered deterministic mechanics. No corpus counts or performance/quality values were measured.

## Resume procedure

Before a corpus-backed run, select a source-compatible representative text sample without using the evaluation set; define whether counts are unique marker origins or accumulated marker instances from the audited FAUSTUS representation; justify `m` before examining downstream candidate/answer outcomes; define origin-reference annotations and the inference-class-specific policy; freeze train/dev/test partitions; then record extraction, cutoff construction, and full inference costs. Keep the fixed-K sensitivity archive labeled as a separate intervention.
