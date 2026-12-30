# R205 · Equal response budgets after a distribution shift

[Protocol](../../research/R205.md) 56fd48a. Fresh synthetic five-state languages from the [R204](../r204/README.md) reversed distribution. For each block of 256 targets, all policies share 48 noisy answers per target. D stops there. H buys 16 independent 48-answer calibration cases. Q buys eight adaptive probes on each of 96 targets. M splits the extra 768 answers equally. V uses the Q budget plus 16 previously acquired calibration winners. Its cold cost is twice the extra response budget. No new structural labels enter selection.

**Allocation.** Rank by [R190](../r190/README.md) competing likelihood mass computed over 1024 candidates, using only 48-answer losses. Keep task order on equal priority. Q retains the first minimum in original shortlist order after any probes. H, M and V count first winners by parity cell, divide add-one counts by smoothed historical base counts as in R204 and resolve tied minima among the top 16 by this ratio. Average uniform tie choices among equal ratios. Each selected model is one 11-byte table.

## Reproduction on Linux x86 with POPCNT

```sh
set -e
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
g++ -std=c++17 -O3 -Wall -Wextra -mpopcnt -shared -fPIC "$d/r185.cpp" "$d/r186.cpp" -o "$p/search.so"
python "$d/r205.py" "$p/run" "$p/search.so"
python "$d/r205_policy.py" "$p/run"
python scripts/check_r190.py "$p/run"
python scripts/r205_analysis.py "$p/run"
```

Xeon Platinum 8573C, uncontrolled clock, GCC 14.2, Python 3.12.14, NumPy 2.3.5. Single-thread construction, batch one, ranking batches of 256. Int64 mass, byte tables, float64 ratios checked independently with fractions. Replay uses three workers. The full simulation includes 64 reserved panel tasks per block to preserve the sampling scheme and generates both potential outcomes for each task. Only the first 16 panel winners are accessible to allocation. The cost comparison charges operations used by each policy, excluding synthetic preparation (231 ms), common catalogue setup (4.011 s), serialization and audits. Peak acquisition RSS 287004 KiB. No inference benchmark or H1/H2/H3 conclusion.

## H06 PASS for the registered Q versus H contrast

|Policy|Extra responses across blocks|Expected exact /768|Rate %|Incremental processing ms|
|---|---:|---:|---:|---:|
|D stop|0|645|83.98|2.31|
|H calibrate|2304|651.41|84.82|596.39|
|Q target individual cases|2304|726|94.53|181.38|
|M split|2304|716.08|93.24|416.42|
|V reuse plus Q|2304 warm, 4608 cold|726.83|94.64|147.69 warm, 738.78 cold|

Q gained 9.71 pp over H. Intervals are paired percentile bootstrap with 10000 draws per block and allocation recomputed in every draw. The registered comparison conditions on the calibration panel. The sensitivity column independently resamples its 16 rows as well.

|Seed|Q minus H pp|95% interval pp|Joint 95% interval pp|
|---|---:|---|---|
|20501|8.26|5.27 to 11.35|5.31 to 11.90|
|20502|9.69|6.45 to 13.17|6.45 to 13.23|
|20503|11.18|7.70 to 14.90|7.62 to 14.90|

The common 48-answer scan and first extension cost 7.990 s. Incremental processing adds measured decision, selected panel acquisition and selected extension times. Q used 106.34 ms to rank and select and 75.04 ms to extend. H spent 591.09 ms acquiring the panel and 5.30 ms selecting. Timings are single reconstructed stage sums, not a paired latency benchmark. Q and V share the same ranking and extensions. Their measured decision-time difference does not establish that V saves compute. External answer charges and the cost of historical base labels remain unpriced.

### Why changing the evidence mattered

Q repaired 81 D errors with zero reversals observed. H gained 14.91 and lost 8.50 in expectation. An exploratory availability check found only 687 targets among the eligible tied minima at 48 answers. Even gold tie resolution could not match Q. Q recovered 42 targets absent from that set, including cases where the answer was already present elsewhere in the 1024-candidate pool. This is a limit of the registered tie-only intervention. It does not constrain every possible prior-based ranker. Extending all evaluation tasks recovered 728 at 6144 extra calls. V gained only 0.83 expected recoveries over Q with archived calibration available. Neither secondary comparison has a registered gate.

Independent replay verified topology exclusions, acceptance, probes, shortlist hashes, losses, candidate ordering and full-language equivalence at both endpoints. Repeating decisions without gold, unused panel rows or raw answers reproduced all selected sets. To reproduce the availability check, sum each outcomes.jsonl row's correct vector and count Q successes with a zero sum. The extra field records recovery under universal extension.

Prefer direct probes at this workload and budget. A different reuse horizon or an inability to query individual targets can change the choice. Next isolate the value of ranking itself by comparing targeted, random and equal-per-task questions at identical response budgets. Use a fresh sample, preserving D and the exact recovery endpoint.
