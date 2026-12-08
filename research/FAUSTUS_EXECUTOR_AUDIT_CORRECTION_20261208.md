# Correction: existing R1/R21 search comparisons (2026-12-08)

This correction follows the executor audit record committed as `a3f47b9` and its initial correction. That record incorrectly proposed adding a generic BFS comparison without adequately reading the existing R1/R21 evidence. In particular, R21b already ran an all-five-property regex-position BFS comparison against marker passing, and R21c already tested path-free and path-retaining variants.

## Verification

Command: `python scripts/verify_bfs_baseline_v2.py`.

Observed: `PASS: checksums, source input hash, 1,620 records, all search outputs/work, candidate parity, 8 caps, and summary` (exit 0). This verifier independently recomputes the archived results from the pinned synthetic raw graph set.

## Corrected evidence boundary

- Pattern-pruned BFS and marker passing produce matching endpoint and shared-candidate sets on all 1,620 records for the Elaboration/Double-Elaboration query.
- The separate bounded exhaustive path enumerator completes and agrees on 1,612 records; eight reach its preregistered per-graph/origin expansion cap. These capped rows do not support exhaustive exactness.
- In R1, no timing was measured and operation counts are not scope-matched because its BFS recognizes one path family while marker passing recognizes five.
- R21b independently verifies marker/BFS accepted records and factored Table-3 outputs on 60 fresh graphs for all five path classes (60/60, zero errors). Its registered equal-condition Q/M timing ratio is 1.0306 (95% CI 1.0238–1.0376) favoring M, but dense strata and compute-weighted suite totals favor Q. R21c verifies 60/60 path-free outputs and reports Q0/M0 1.1383 (CI 1.1278–1.1477); its path-retaining diagnostic is Mpath/M0 1.1022 (CI 1.0938–1.1106). Both are synthetic, host-specific executor results.
- Current R21b output replay passes 60/60, but full archive integrity fails on a stale README hash. Commit `5c00277` changed that archived README without refreshing its manifest; the preceding replay archive incorrectly reported the full-manifest check as clean. The actual current replay, R21c verifier and summary recomputation are preserved in [`results/faustus_r21_evidence_recheck_20261208_r1`](../results/faustus_r21_evidence_recheck_20261208_r1/README.md).
- The archive is a secondary analysis of already seen synthetic graphs, not independent confirmation, natural-language evidence, or H1/H2/H3 evidence.
- R21b/R21c already cover the all-five-property synthetic executor comparison; do not run a duplicate. The remaining program question is representation acquisition and complete raw-language serving cost.

## H/T/D/C/U

- **H:** Rechecks should reproduce existing bounded outputs, expose stale provenance accurately, and prevent duplicate executor experiments.
- **T:** Reran R1, R21b and R21c independent output checks and R21c registered summary analysis; inspected commit ancestry for the R21b stale hash.
- **D:** R1 output/work replay passes; R21b output verifier passes but wrapper fails archive integrity on README only; R21c verifier passes. No experimental timing was rerun.
- **C:** Synthetic generated inputs, code/protocol assumptions, and host-specific timing limit generalization. Hash mismatch affects documentation provenance, not the output rows validated independently.
- **U:** No raw-language representation experiment or H1/H2/H3 evidence was generated; reviewer-gated candidates remain blocked.

The earlier wording remains in the immutable commit history; this correction supersedes its next-test recommendation. Overall objective remains ACTIVE / NOT COMPLETE.
