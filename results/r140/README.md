# R140 complete separation PASS, no downstream improvement

[Plan](../../research/R140.md), runner 762afc2. R139 synthetic development replay only. Among 1536 traces, 1307 reached gap four by call 44. Columns count complete separation of the leader from every nearest rival, with paired greedy minus random percentage points and 95% intervals.

|Seed|Eligible|Greedy|Random|Difference|
|---|---:|---:|---:|---|
|13901|432|377|50|75.69 [71.53, 79.63]|
|13902|445|394|44|78.65 [74.83, 82.47]|
|13903|430|369|40|76.51 [72.56, 80.47]|

The plain prefix was already correct on all 1307. Neither method changed any output. No inference benefit or general accuracy conclusion follows. The separate known failure 13803501 remained wrong despite covering all 15 rivals versus seven at random. Each extra answer changes any pair's mismatch difference by at most one. With a lead of at least four, four probes cannot force a strict reversal. The independent packed replay verified that the original leader remained a minimizer everywhere. Only tie order could change the selected ID. Next move verification to gap two.

Incremental median verification 257–268 µs greedy, 234–244 µs random. Both include dense score copy, constructing coverage, simulated answers and decoding. Excludes archived prefix, setup and downstream execution. CPU Xeon Platinum 8573C, Python 3.12.14, NumPy 2.3.5, integer operations, alternating single measurements, one thread, batch one, uncontrolled clock. No fit, RAM or energy measurement. Audit us gives min, median, max. Contrast lists fraction, limits, gains and regressions. Requires archived R139 and R138 traces.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python experiments/faustus_minimal/dfa_reconstruction/r140.py /tmp/new140
python scripts/check_r140.py /tmp/new140
```
