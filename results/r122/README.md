# R122 exact identification costs

**UNCERTAIN** under the [registered rule](../../research/R122.md) at 6a33354. All 4,608 routes recovered the target uniquely. Each mean covers 512 synthetic development tasks. The final column gives balanced minus random modeled total time with 100 µs additional delay per call and paired 95% intervals.

|Seed|Random µs / calls|Balanced µs / calls|First pair µs / calls|Difference µs|
|---|---|---|---|---|
|12201|624 / 84.57|4113 / 18.42|297 / 19.86|−3126 [−4280,−2005]|
|12202|653 / 83.01|4101 / 17.99|339 / 19.25|−3055 [−4232,−1936]|
|12203|773 / 83.24|6287 / 18.47|351 / 19.88|−963 [−2357,409]|

The first pair policy asks the earliest word on which the two lowest remaining catalog IDs disagree. Each such answer eliminates at least one candidate. It saved both calls and compute against random in each sample. Balanced saved only 1.26–1.46 more calls on average. Its estimated crossover against first pair was 2.65, 3.00 and 4.19 ms extra per answer respectively. These are point estimates assuming constant serial delay. The delay is simulated. The pair comparison is secondary. Fixed arm rotation, host variation and a single observation per route limit timing inference.

The dense replay checks shared starts, answers, unique words, active choices and unique final IDs, sharing the R110 table. Summary arrays give mean measured µs and calls, or for contrasts modeled mean difference, lower and upper limits and crossover in µs (negative means already cheaper). Single CPU thread, batch one, integer filtering, clock uncontrolled. Shared setup 2.77 s, whole process 13.82 CPU s and 162024 KiB peak RSS. See host.json. Construction assumes a known catalog and noiseless access. No inference speed or generator claim.

Run from root with R110 dependencies and fresh output paths.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python experiments/faustus_minimal/dfa_reconstruction/r122.py /tmp/tasks122.jsonl
python scripts/check_r122.py /tmp/tasks122.jsonl
```
