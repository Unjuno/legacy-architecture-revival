# R151 graph likelihood — UNCERTAIN

[Protocol and derivation](../../research/R151.md), corrected code ee828c7 after [empty attempt](../r151/README.md). Same R150 observations, no new calls. Equal-vote primary control, 256 tasks per block.

|Seed|First graph|Summed graph|Difference pp [95%]|Language before → after|
|---|---:|---:|---|---|
|15001|174|177|1.17 [−2.34,4.30]|172 → 171|
|15002|174|183|3.52 [0.39,6.64]|173 → 179|
|15003|173|176|1.17 [−1.95,4.69]|167 → 168|

Multiple graphs tied at the minimum in 202 of 768 primary rows. Selection changed in 134. Graph gains 35, regressions 20. Language recovery rose from 512 to 518. Descriptively on cross-graph traces graph recovery went from 537 to 543 but language recovery fell from 524 to 520. On known-rate traces graph recovery went from 540 to 556 and language recovery from 530 to 539. These paired replays share targets. No evidence for a general two-point gain. Graph mass can prioritize a different tied language but cannot change a unique minimum under these assumptions.

Packed replay checked all 2304 selections independently with integer sums. Audit graph and language arrays list old and new counts, fractional difference, limits, gains and losses. Timing rows min, median, max in µs for tie resolution and full dense selection. Primary median tie resolution 9.87–10.08 µs, dense selection 193–198 µs. These exclude R150 acquisition and execution. Fixed route order, single measurements, R150 machine and versions, integer CPU, one thread, 5.11 runner CPU seconds. No training. Retain first minimum as baseline. Next test whether active queries can be replaced with a reusable offline-selected panel to reduce per-task cost, including a uniform-panel control.

```sh
OPENBLAS_NUM_THREADS=1 python experiments/faustus_minimal/dfa_reconstruction/r151.py /tmp/new151
OPENBLAS_NUM_THREADS=1 python scripts/check_r151.py /tmp/new151
```
