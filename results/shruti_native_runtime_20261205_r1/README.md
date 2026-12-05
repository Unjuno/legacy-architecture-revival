# R35 native SHRUTI-inspired runtime comparison

**Status: FAIL_NARROW_H3; independent audit PASS.** This is a backend-matched C++20 comparison of a project-defined owner-partitioned asynchronous unary-Horn executor against indexed sequential forward chaining. It does not reproduce the Connection Machine CM-5, test H1/H2, or identify a historical failure cause.

## Question and registered decision

R35 tested whether the R34 asynchronous runtime's poor complete-path speed could be attributed mainly to Python multiprocessing/serialization, by implementing both methods in one optimized C++20 binary and using fresh inputs. The H3 pass criterion was: exact independent audit, lower 95% seed-cluster CI for sequential/asynchronous complete-path speed ratio at least 2.0, and upper 95% CI for asynchronous/sequential peak RSS ratio at most 1.0.

## Result

- 120/120 cells completed; no method errors or timeouts.
- 80 balanced primary cells over ten seed clusters; 40 hub-skew cells are diagnostics.
- Independent verification PASS: regenerated all 60 inputs; independently replayed least-fixed-point closure, all 122,880 answer rows, SplitMix64 owner assignment, routing/events, per-owner digests, operation counts and archive checksums. Zero discrepancies.
- Registered mean seed-balanced sequential/asynchronous full-path ratio: **0.32469**, seed-cluster percentile 95% CI **[0.31089, 0.33909]**. The asynchronous method was about **3.08× slower** in the reciprocal summary. The upper speed CI is below 2.0, so the registered speed gate fails.
- Registered asynchronous/sequential peak RSS ratio: **3.89684**, 95% CI **[3.85677, 3.94998]**; memory gate fails as well.
- Thus H3 is **FAIL_NARROW_H3**. Native matching improved over R34's Python implementation, but did not remove the gap for this mechanism/workload.

Primary complete-path summaries (means over 40 cells each; seconds):

| Rules/facts | DAG depth | Sequential | Asynchronous | Mean per-cell sequential/asynchronous ratio | Mean peak RSS sequential / async (KiB) |
|---:|---:|---:|---:|---:|---:|
| 1,000 | 4 | 0.00727 | 0.00975 | 0.7492 | 21,880 / 21,880 |
| 1,000 | 16 | 0.00864 | 0.01917 | 0.4554 | 21,880 / 21,880 |
| 10,000 | 4 | 0.02382 | 0.43441 | 0.0598 | 21,880 / 92,636 |
| 10,000 | 16 | 0.03393 | 1.09619 | 0.0343 | 21,880 / 204,655 |

The degradation with larger rule/fact sets is consistent with queue/event duplication and per-worker predicate/entity deduplication storage dominating this implementation. This is a mechanism-level diagnostic, not proof that a particular cost alone caused the entire gap.

## Protocol and reproducibility

- Frozen source commit: `035e00329aef439fa77e1fbe48588ab06289dccb`.
- 10 fresh seeds; 256 predicates and entities; 1,000/10,000 rules and initial facts; 4/16-layer DAGs; 512 membership queries per theory; 2/4 async workers; balanced and hub-skew strata.
- Both methods use the same `g++ 14.2.0 -O3 -std=c++20 -pthread` binary and input files. OpenSSL 3.5.7 EVP SHA-256 provides closure digests.
- Complete path includes process launch, input parsing, setup, inference, query and output. Build was separately recorded as offline cost (3.046 s).
- Host: Python 3.12.14, Linux x86_64, five affinity CPUs, cgroup quota four CPUs, memory limit 16 GiB. No accelerator. Peak RSS is max of sampled `/proc` VmRSS and native `getrusage(RUSAGE_SELF).ru_maxrss`, in KiB.
- Seed-cluster bootstrap: 20,000 resamples; Python `random.Random(20261206)` for speed and seed `20261207` for memory; percentile indices 499/19499.

Re-run from repository root:

```bash
python experiments/shruti_cm5/native_runtime.py --run results/shruti_native_runtime_20261205_r1 035e00329aef439fa77e1fbe48588ab06289dccb
python scripts/verify_r35_native_runtime.py results/shruti_native_runtime_20261205_r1
python scripts/analyze_r35_native_runtime.py results/shruti_native_runtime_20261205_r1
```

Do not rerun into the existing immutable archive; choose a new archive path for any repeat.

## Files

- `cells.jsonl`: exact per-cell answers, hashes, timings, sampled/OS peak RSS and counters.
- `inputs/`: all 60 generated TSV inputs.
- `native_runtime.cpp`, `native_runtime`: exact source and binary used.
- `build.json`, `build.log`, `environment.json`, `summary.json`.
- `verification.json`: independent audit output.
- `analysis.json`: registered decision and all 20,000 bootstrap draws for both endpoints.
- `SHA256SUMS`: archive manifest for inputs, source, binary, cells, analysis, and README. `verification.json` is intentionally excluded because the verifier rewrites itself; its status is recorded in the report and can be regenerated.

## Limitations and next step

This is a synthetic unary-Horn operationalization. It omits SHRUTI's full multi-argument variable binding, synchrony/binding bank, and specialized CM-5 active-message hardware. Same-backend comparison controls broad language/framework mismatch but cannot establish architecture-independent performance. The C++ async implementation stores a per-worker `seen[predicate]` hash set and fans messages to dependent owners; the high memory and growing latency suggest those data structures deserve direct operation/storage profiling before another implementation is proposed. R35 offers evidence against attributing R34's failure solely to Python overhead, but is not a general rejection of SHRUTI or parallel inference.

The overall research goal remains **ACTIVE**. Next research should test another source-grounded classical computation or representation transfer and keep H1/H2/H3 separate.
