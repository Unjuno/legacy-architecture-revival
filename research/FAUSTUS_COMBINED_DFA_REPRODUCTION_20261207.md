# Reproduction of combined versus disjoint FAUSTUS path automata

Date: 2026-12-07. Classification: **exploratory reproduction of an existing synthetic mechanics/operation-count comparison; not confirmatory and not an H3 test**.

## Hypothesis, protocol, and decision

- **H:** On the original 24 seeded synthetic graphs, the combined Figure 8 DFA and five disjoint Table 2 path DFAs return the same accepted marker/property records and Table 3 candidate sets; the combined DFA uses fewer state expansions and edge-transition attempts because it shares prefixes.
- **T:** Re-run the committed `experiments/faustus_minimal/combined_dfa_audit.py` from this checkout; compare the new 24 rows against the archived 2026-12-03 metrics on all non-time fields and inspect recognition-only nanosecond timings. No new graph inputs were created; the runner regenerated the same deterministic workload in memory. Archive output is `results/faustus_representation_pilot/combined_dfa_audit_20261207_reproduction/`.
- **D:** Structural reproduction passes only if all 24 configurations and every non-time metric match the archive exactly. Operation-count hypothesis passes only if combined state and edge counts are lower for all 24 cases. Timing is descriptive; no threshold or architecture speed claim is registered.
- **C:** Both methods share the same scheduler, Python runtime, graph representation, and compiler choices; the deliberately duplicated DFA baseline is not an optimized generic graph-search baseline. Planted shared-hub paths increase collisions. Runtime variation may reflect host noise and interpreter scheduling.
- **U:** One host/runtime, one deterministic 24-case synthetic family, no peak-memory/energy measurement, no generic BFS/MLP baseline, and no text extraction, graph construction, agenda evaluation, or output-cost measurement. The registered source plan excludes speed thresholds and this replay is not independent confirmation.

## Results

All 24 configurations and all compared structural fields match the archived rows exactly (zero discrepancies across 15 fields per row, including accepted/candidate counts, state/edge counts, and Table 3 candidate diagnostics). The combined DFA used fewer state expansions and edge attempts in all cases. Median disjoint/combined ratios were **1.646×** for state expansions (minimum 1.468×) and **1.667×** for edge attempts (minimum 1.469×).

Recognition-only timing was faster for the combined DFA in 22/24 cases, but the per-case disjoint/combined ratio ranged **0.711×–3.848×**; median 1.757×. This range is too unstable for a speed claim. Median new-run recognition times were 18.37 ms (combined) and 23.29 ms (disjoint), compared with 17.17 ms and 22.12 ms in the old run. Candidate pairing is reported in the metrics but the current timer stops before it; candidate counts grow to 859,081 in the densest workload, so recognition timing is not an end-to-end reasoning cost.

**Decision:** `PASS_REPRODUCTION_AND_OPERATION_COUNTS; TIMING_UNCERTAIN; H3_NOT_TESTED`. This supports the narrow proposition that prefix sharing reduces explicit automaton-state and edge-transition work against this intentionally duplicated Table-2 baseline. It does not establish lower asymptotic complexity than graph search, runtime speedup under controlled conditions, memory savings, total answer latency, or efficiency over an MLP. It says nothing about representation learning or historical causes.

## Reproduction and integrity

From repository root:

```bash
python experiments/faustus_minimal/combined_dfa_audit.py --out results/faustus_representation_pilot/combined_dfa_audit_20261207_reproduction
python scripts/verify_faustus_combined_dfa_reproduction.py --old results/faustus_representation_pilot/combined_dfa_audit_20261203/metrics.json --new results/faustus_representation_pilot/combined_dfa_audit_20261207_reproduction/metrics.json --report results/faustus_representation_pilot/combined_dfa_audit_20261207_reproduction/reproduction_audit.json
```

The runner writes input-seed specifications, configuration rows, raw per-configuration metrics, environment, and SHA-256 sums. The reproduction verifier is a separate script and checks exact equality for the preregistered structural fields while treating wall time as descriptive. Its report includes old/new metrics hashes, current audit-script and engine hashes, Git head at audit time, and timing ratio summary. It does not rewrite the old archive. All three result artifacts (`manifest.json`, `metrics.json`, `reproduction_audit.json`) are listed in `SHA256SUMS`.

## Next experiment

If H3 is pursued for this mechanism, compare the combined DFA with (i) an optimized multi-pattern graph-search/automaton baseline and (ii) an adequate lightweight MLP on identical prebuilt graph/query inputs. Separately time graph construction, recognition, compatible-pair generation, candidate filtering, agenda, and answer serialization; capture peak RSS and batch/throughput behavior. Preregister graph size, degree, marker density, output density, warmup/repeats, hardware, backend, and correctness gates. Use multiple fresh graph seeds and report per-family uncertainty. Hold runtime graph input fixed to isolate H3; later measure the entire text-to-answer path for H1/H2. Do not infer anything about Norvig's historical failure causes from these measurements.
