# R6b RETE/TREAT locality and scale sweep r1

Status: **MIXED, CONDITION-DEPENDENT H3 EVIDENCE**. Independent audit passes all saved answer sets. Six of 16 method×scale×regime comparisons meet the preregistered local H3 criterion; ten fail it. These are synthetic Python matcher results, not a general architecture result.

## Protocol and workload

The preregistration is [R6_RETE_TREAT_SWEEP_PLAN.md](../../research/R6_RETE_TREAT_SWEEP_PLAN.md), frozen with implementation in commit `f5e1401` before workload generation. It compares RETE-style beta-memory propagation, TREAT-style conflict-set maintenance, and an adaptive indexed join-order recompute baseline with predicate/argument indexes and a greedy selective-condition choice.

Workload matrix: 2 scales × 4 update regimes × 5 seeds = 40 cells. Each cell uses 60 updates and 3 timed repetitions per method. Small cells: 16 rules, 120 WMEs, 32 entities. Large: 64 rules, 480 WMEs, 96 entities. Regimes: irrelevant predicate updates; in-scope isolated alpha matches; final-premise insertions that complete 30 preloaded witnesses, then delete them; and mixed random in-scope insert/delete updates. One warm-up per method is discarded. The timed path includes JSON decoding, matcher initialization, updates, result retrieval and canonical output serialization. Oracle verification is outside timed intervals. Maximum canonical serialized runtime state and `ru_maxrss` are replayed in fresh processes.

## Independent audit

Final status: `R6B_INDEPENDENT_AUDIT_PASS`. It independently scans predicate-matching WMEs without argument indexes, beta memories or the adaptive planner. It verifies 2,440 unique full prediction states, then matches all 21,600 method/repeat update hashes and all initial-answer hashes. All 300 join-completing insertions increase the answer count. There are zero answer or cross-method mismatches.

The first audit attempt is preserved in `audit_attempt1.json`: it reported 290 false witness failures because its comparison baseline was stale across deletion events. The correction compares every insertion against the state immediately preceding that event. It did not alter workload, predictions, timing or analysis thresholds. The verifier also groups WME records by predicate only to avoid scanning irrelevant predicates; it still enumerates all matching-predicate facts and performs no value-indexed join.

## Results by cell

Speedup is adaptive indexed recomputation divided by the classical method. CIs are paired seed-cluster bootstrap intervals (20,000 replicates, RNG `random.Random(20261206)`; three timings averaged within each of five seeds). Memory ratios compare mean across-seed maximum serialized state and per-process peak RSS against the adaptive baseline. `PASS` requires mean speedup ≥2×, CI excluding 1, and both memory ratios ≤1.

| Scale / regime | RETE-style speedup (95% CI) | State / RSS ratio | Status | TREAT-style speedup (95% CI) | State / RSS ratio | Status |
|---|---:|---:|---|---:|---:|---|
| Small / irrelevant | 12.48× (12.00–13.04) | 0.95 / 0.983 | **PASS** | 14.56× (13.34–15.77) | 0.61 / 0.978 | **PASS** |
| Small / isolated alpha | 9.06× (8.25–9.61) | 0.96 / 0.983 | **PASS** | 5.87× (5.56–6.19) | 0.61 / 0.983 | **PASS** |
| Small / join-completing | 3.70× (3.24–4.15) | 0.74 / 0.983 | **PASS** | 0.88× (0.75–1.01) | 0.52 / 0.983 | **FAIL_NARROW_SCREEN** |
| Small / mixed random | 9.06× (8.49–9.59) | 1.08 / 0.980 | **FAIL_NARROW_SCREEN** | 5.78× (5.56–5.99) | 0.67 / 0.981 | **PASS** |
| Large / irrelevant | 6.18× (6.05–6.33) | 3.46 / 1.054 | **FAIL_NARROW_SCREEN** | 7.07× (6.85–7.27) | 1.29 / 0.984 | **FAIL_NARROW_SCREEN** |
| Large / isolated alpha | 5.33× (5.08–5.57) | 3.47 / 1.054 | **FAIL_NARROW_SCREEN** | 2.40× (2.31–2.51) | 1.30 / 0.982 | **FAIL_NARROW_SCREEN** |
| Large / join-completing | 4.67× (4.40–4.94) | 2.77 / 1.041 | **FAIL_NARROW_SCREEN** | 1.32× (1.22–1.42) | 1.03 / 0.976 | **FAIL_NARROW_SCREEN** |
| Large / mixed random | 5.20× (5.01–5.38) | 3.61 / 1.054 | **FAIL_NARROW_SCREEN** | 2.34× (2.26–2.40) | 1.35 / 0.984 | **FAIL_NARROW_SCREEN** |

## Interpretation

- The algorithmic benefit is conditional. At the small scale, both mechanisms pass for irrelevant and isolated alpha updates; RETE-style also passes for join-completing updates, while TREAT-style is slower than adaptive recomputation in that regime. TREAT-style passes the small mixed regime; RETE-style misses its state-memory gate there.
- At the large scale, all latency comparisons favor the incremental methods (2.34–7.07×), but none meets the registered memory conjunction. RETE-style serialized state is 2.77–3.61× the adaptive baseline and RSS 4.1–5.4% higher. TREAT-style state is 1.03–1.35× larger even where RSS is lower or tied.
- This supports a narrow H3 advantage under six specific small-workload regimes, with explicit resource conditions. It does not establish scalability: the larger cells lose the combined memory criterion. No H1/H2 or historical-cause hypothesis was tested.
- Implementations cover positive three-condition binary rules only, not complete OPS5. The adaptive join-order baseline is stronger than the earlier fixed-order baseline but remains a Python prototype, not a mature Datalog/production-system engine. One virtualized CPU host and five seeds limit generalization. No energy was measured.

## Reproduction

See [experiment instructions](../../experiments/rete_treat/README.md). The archive contains the frozen config, all 40 workloads, every unique full prediction, all 21,600 per-method/per-repeat timing and hash rows, 120 fresh-process memory records, run log, analysis JSON, final verification summary, provenance, failed first audit note and checksums. Source/protocol commit before execution: `f5e1401`.
