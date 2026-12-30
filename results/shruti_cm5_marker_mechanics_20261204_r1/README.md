# SHRUTI-CM5 marker-frontier mechanics screen

**Current audited status: TRACE_AUDIT_PASS for the registered restricted mechanics invariant.** The initial summary emitted `MECHANICS_PASS`; a later audit noticed redundant candidates pruned before expansion in 7,176/9,792 queries (251,148 prune events). Because the original gate wording was ambiguous, we clarified it and preregistered an independent trace audit before writing the verifier. That verifier reports zero trace, event-count, expansion-invariant, marker, oracle, or answer mismatches across all 9,792 rows; all four archived data hashes match. This result verifies only the restricted finite mechanics subset.

## Hypothesis and test

H: on the restricted positive single-antecedent Horn subset, the integer-marker backward frontier answers all finite ground queries identically to an independently implemented bottom-up least-fixed-point oracle for three fixed seeds, all 1,088 unary/binary ground queries per seed, max proof depth six, and simulated partition counts 1, 2, and 4.

The registered plan is [R3_SHRUTI_CM5_MARKER_MECHANICS_PLAN.md](../../research/R3_SHRUTI_CM5_MARKER_MECHANICS_PLAN.md); frozen implementation commit: `0b219e27d92bc4beccd4023e5fa5a554fe66ba00`. Run command:

```bash
python experiments/shruti_cm5/marker_mechanics.py \
  --run results/shruti_cm5_marker_mechanics_20261204_r1 \
  0b219e27d92bc4beccd4023e5fa5a554fe66ba00
```

## Observed result

- Exact answer agreement: **9,792 / 9,792**, across 3 seeds × 1,088 queries × 3 partition-count settings; zero answer mismatches.
- Controlled chain: the `u0(e0)` source fact has minimum proof depth 0 and `u1`–`u6` have depths 1–6 in the independent oracle.
- Duplicate-candidate diagnostic: **7,176 / 9,792** query executions pruned at least one already dominated/equal candidate (251,148 prune events; maximum 93 in one query). Pruning occurs before expansion. The clarified invariant requires that a key is expanded at most once at the same or worse remaining-depth budget; candidate pruning is counted separately. The independent verifier confirms the invariant for every archived trace.
- Final audited decision: **TRACE_AUDIT_PASS** for mechanics and trace integrity; still not an architecture performance test and not a confirmatory H1/H2/H3 result.
- Descriptive whole-process wall time: 3.524 s; peak process RSS: 309,888 KiB. These include Python/runtime, retained records and JSONL serialization; single-host wall-time fluctuations are not evidence of architecture advantage. No historical CM-5 comparison is available.

## Causal and scope limits

This project-authored synthetic screen reconstructs only finite ground facts and safe positive unary/binary one-premise Horn rules. It is not SHRUTI-CM5 source-code or workload reproduction. Partition IDs merely route/log messages within one process; no network, parallel execution, oscillatory units, multiple-instantiation switch, type hierarchy, or multi-antecedent reasoning is implemented. The 1994 CM-5 report itself describes a positive specialized-hardware feasibility demonstration on random structured KBs, not a failed mechanism whose cause this experiment can establish. H1, H2, H3 and historical causation remain untested.

## Preserved outputs and integrity

`theories.json` stores all three generated KBs; `query_results.jsonl` stores all 9,792 predictions and message traces; `summary.json` and `environment.json` preserve measurements and context. `SHA256SUMS` covers all four files. Check from this directory with `sha256sum -c SHA256SUMS`.

The correction is additive; raw outputs are not modified. The clarified invariant and trace audit were committed before verifier implementation. Any new experiment gets a separate archive. Next, expand semantics toward authentic SHRUTI multiple-instantiation/multi-antecedent behavior before making any runtime or architecture claims.


Independent verification command: `python scripts/verify_shruti_marker_trace.py`. The verifier does not import the experiment runner; it regenerates bounded forward closure, independently replays reverse traces, and checks counters, markers, answer witnesses, record uniqueness and raw archive hashes. Result: `TRACE_AUDIT_PASS`, 9,792 unique rows, zero failures, all four checksums valid.
