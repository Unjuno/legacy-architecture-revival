# R165b · Refreshing the shortlist — FAIL

[Registered replacement](../../research/R165.md), de9a057. The [invalid initial run](../r165/README.md) failed transcript equality due to stale local costs. Its raw data remain excluded. Replacement uses 768 disjoint fresh languages from 18709 eligible. Synthetic development, 24 fixed plus four adaptive questions, 5% independent flips paired by step. All 3072 routes passed dense replay including the failed invariant.

|Seed|S fixed|F final only|T question refresh only|U both|U minus S pp [paired 95%]|
|---|---|---|---|---|---|
|16511|189|189|191|194|1.95 [−0.78,4.69]|
|16512|172|172|174|175|1.17 [−1.56,4.30]|
|16513|192|192|190|190|−0.78 [−3.13,1.56]|

All upper limits fall below five points. U gained 22 and lost 16 vs S, leaving 730 unchanged. Despite 762 changed transcripts, exact recovery went from 553 to 559. T scored 555. F neither gained nor lost correct answers. Keep S for this budget. These are acquisition results with a shared classical executor. No generator or inference speed claim.

## Why entry is insufficient

[Post hoc](entry.json) among 120 initial omissions, U moved 29, 22, 25 and 12 targets into the top sixteen for the first time after questions 25–28 respectively. Another 32 never entered. Only five won, all entering after question 25. F's counterfactual top sixteen admitted 81 at some point and none won. Entry arrays end with never entered. This association does not establish that earlier entry would cause recovery. Next compare moving the adaptive boundary earlier at the same 28 calls against S. The diagnostic first hit a NumPy integer cast exception and was rerun with Boolean mismatches. The primary checker was unaffected.

## Costs and replay

Median build plus execution of 64 length-64 strings across seeds, µs: S 600–638, F 637–693, T 1442–1692, U 1447–1767. Repeated full sorting is charged. Layout differs from R164. Setup through R128 exclusions 4.733 s, shared archived panel 0.301 s, packed codes 0.015 s (224056 bytes), additional contiguous copy for global updates 0.165 s (28623154 bytes). Combined peak RSS 189996 KiB. No arm-specific peak, external latency or energy measurement. Xeon Platinum 8573C, uncontrolled clock, Python 3.12.14, NumPy 2.3.5, integer CPU single thread, one task per batch, one rotated measurement per arm. Audit us matrices have minimum, median and maximum rows over build, execution and total. Contrasts list mean, limits, gains and losses.

Use prior inputs including the invalid R165 target IDs for exclusion.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
tmp=$(mktemp -d)
python experiments/faustus_minimal/dfa_reconstruction/r165.py "$tmp/run"
python scripts/check_r165.py "$tmp/run" > "$tmp/audit.json"
python scripts/r165_entry.py "$tmp/run" | diff results/r165b/entry.json -
```
