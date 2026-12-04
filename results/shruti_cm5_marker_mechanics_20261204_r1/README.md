# SHRUTI-CM5 marker-frontier mechanics screen

**Final status: UNCERTAIN under the preregistered decision rule.** The first-run summary emitted `MECHANICS_PASS`, but post-run audit found that the registered no-duplicate-state-expansion condition was not met: 7,176 of 9,792 per-query executions suppressed at least one duplicate state. Raw inputs and predictions remain unchanged. The semantic answer-parity subcriterion did pass; the combined registered gate did not.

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
- Duplicate-state condition: **7,176 / 9,792** query executions suppressed at least one repeated state; maximum suppressed duplicates in one query was 93. This violates the preregistered `no duplicate state expansion` gate. The original runner did not enforce this gate before writing its `MECHANICS_PASS` label, so the label is superseded by this audit.
- Final combined decision: **UNCERTAIN**. Semantic parity passes; termination within the finite bound is observed; the no-duplicate criterion fails. No performance claim and no confirmatory H1/H2/H3 result.
- Descriptive whole-process wall time: 3.524 s; peak process RSS: 309,888 KiB. These include Python/runtime, retained records and JSONL serialization; single-host wall-time fluctuations are not evidence of architecture advantage. No historical CM-5 comparison is available.

## Causal and scope limits

This project-authored synthetic screen reconstructs only finite ground facts and safe positive unary/binary one-premise Horn rules. It is not SHRUTI-CM5 source-code or workload reproduction. Partition IDs merely route/log messages within one process; no network, parallel execution, oscillatory units, multiple-instantiation switch, type hierarchy, or multi-antecedent reasoning is implemented. The 1994 CM-5 report itself describes a positive specialized-hardware feasibility demonstration on random structured KBs, not a failed mechanism whose cause this experiment can establish. H1, H2, H3 and historical causation remain untested.

## Preserved outputs and integrity

`theories.json` stores all three generated KBs; `query_results.jsonl` stores all 9,792 predictions and message traces; `summary.json` and `environment.json` preserve measurements and context. `SHA256SUMS` covers all four files. Check from this directory with `sha256sum -c SHA256SUMS`.

The correction is additive; raw run outputs are not modified. Next work: patch the runner to separate *repeated candidate discovery* from *actual repeated state expansion*, make the precise invariant executable, register that amendment before any new run, and only then decide whether this abstraction merits an expanded SHRUTI subset or should be parked.
