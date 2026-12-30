# SHRUTI-inspired indexed query comparison: confirmatory scale-up

Status: preregistered 2026-12-04, after the exploratory r1 archive and before generating any confirmation data. The previous r1 remains immutable. This scale-up tests only a narrow single-host data-structure hypothesis; it does not test source-faithful SHRUTI, H1/H2, or broad H3.

## Why this confirmation exists

The exploratory r1 screen compared integer-coded relation rows against string tuples on 20 entities, 50 cells, and 100 queries/cell. Correctness passed, operations tied, query latency was inconclusive, and setup-inclusive execution favored the relational baseline. Its bootstrap unit was not preregistered. This new study expands the workload and fixes the statistical procedure before collection; it is a new seed/workload and must not be pooled with r1.

## Hypotheses and primary endpoints

- **H-mechanics:** For the same acyclic three-antecedent rule and saved query list, the phase-coded bank executor and indexed tuple executor return the exact same answers as an independent exhaustive relational join.
- **H-efficiency, narrow candidate:** On a single CPU, the phase-coded implementation improves the complete input-load + index-build + first-query-batch latency compared with the indexed tuple baseline, with exact answer parity and no peak-RSS increase. The primary metric is the paired per-cell ratio `phase-coded / indexed tuple`; `<1` favors phase coding. The query-only repeated-batch ratio and memory ratio are secondary.
- This is not evidence for a general SHRUTI advantage: both methods implement the same indexed multiway join, and integer IDs are only a marker-inspired representation.

## Workload and measurements

Use fixed seeds `{107, 211, 307, 401, 503}` and entities `e0..e127`; `e126,e127` are reserved from relation rows. Generate three relations, exactly `k` unique tuples each, for `k ∈ {16,64,256,1024}`, in sparse and dense strata (40 cells total). Every cell contains the controlled proof `P0(e0,e1), P1(e1,e2), P2(e2,e8)` for `R(e0,e8)` and the guaranteed negative query `R(e126,e127)`. Generate 500 unique ordered query pairs from those two controls followed by the first 498 remaining pairs in lexicographic Cartesian order.

For the sparse stratum, sample decoys from available entities `e0..e125` and pools `A={e1..e32}`, `B={e1}∪{e33..e63}`, `C={e2}∪{e64..e94}`, `D={e2}∪{e95..e125}`: P0 uses available×A, P1 uses B×C, and P2 uses D×available. Thus only the controlled values e1 and e2 are shared at the adjacent join boundaries. For the dense stratum, sample each relation uniformly without replacement from available×available pairs while retaining its controlled tuple. Use at least `k` unique candidate rows per stratum and seed; abort with a preserved `NOT_RUN` record if any generator capacity assertion fails.

Compare two isolated standard-library Python worker processes per cell at full relation capacity `k2=1024`: phase-coded integer entity IDs and indexed tuple strings. Each worker reads the exact saved input, builds left-key indexes, runs one cold batch of 500 queries and five timed repeat batches after one warm-up, and saves every answer, proof count, operation count, setup/load time, query timings, input bytes, and process peak RSS. Worker startup is excluded from both methods. No capacity truncation or accelerator is used in the speed comparison. The independent verifier constructs the exact answer relation using a separately written nested hash-index join and checks every query/output row.

## Statistical procedure fixed before collection

The independent sampling unit is the **seed**, not an individual query or theory cell. For each seed average its eight paired cell ratios (four k values × two strata); resample five seed clusters with replacement 20,000 times. Use Python `random.Random(20261205)` and percentile order statistics at zero-based indices 499 and 19,499 for a 95% interval. Apply the same procedure to complete-path latency, repeated query-batch median latency, and peak RSS. No query-level bootstrap is permitted. Save all per-cell paired values and the exact analysis script.

## Decisions

- `QUERY_AUDIT_PASS` requires all 40 cells, 20,000 queries, all worker outputs and hashes to match the independent oracle and frozen workload.
- `PASS_NARROW_SCREEN` requires the 95% upper bound of the complete-path ratio below 1.0, exact parity, and the 95% upper bound of the peak-RSS ratio at or below 1.0. A query-only improvement without complete-path improvement is not a pass.
- `FAIL_NARROW_SCREEN` if the 95% lower bound of the complete-path ratio is above 1.0, or if a correctness mismatch occurs. Otherwise report `UNCERTAIN`; do not tune the viewed workload or retest the same seeds.
- The original project-level target (≥2× end-to-end speed, precision loss ≤1 pp, memory no greater than teacher) is not relaxed or replaced by this screen. This small symbolic comparison cannot establish that target.

## C/U and next step

This project-authored join workload measures no natural-language quality, learned representation, offline teacher cost, CM-5 SPMD, asynchronous message transport, oscillator synchrony, or energy. It is a confirmation of the single-host join microtask only. If it passes, require a rights-cleared structured reasoning benchmark and compare teacher-derived structure, classical execution, and adequate small MLP/student baselines as separate H1/H2/H3 experiments. If it fails or is uncertain, preserve the negative result and select a different historical mechanism with a genuine computational distinction from indexed relational joins.

## Audit correction record (2026-12-04)

The first independent verifier run found no answer, proof-count, counter, timing, or hash mismatches, but it erroneously checked for reserved IDs `e18/e19` inherited from the previous 20-entity study. This plan reserves `e126/e127`. Preserve the first audit output as `verification.json`; correct the verifier's reserved-ID check, save the rerun as `verification_final.json`, and do not alter the execution inputs or rows. This is a verifier implementation correction, not a change to the experiment or its decision criteria.
