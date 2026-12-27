# R144 direct structure recovery — FAIL

[Registration](../../research/R144.md), runner 5b5ec0b. Synthetic development only. 24 passive distinct words, independent 5% flips, identical observations per route. Counts of equivalent languages per 256, direct minus classical paired percentage points with 95% intervals.

|Seed|A classical|B direct|C assisted|B grammar valid|B minus A|
|---|---:|---:|---:|---:|---|
|14401|68|0|67|130|−26.56 [−32.03, −21.48]|
|14402|82|0|80|155|−32.03 [−37.89, −26.17]|
|14403|59|0|62|152|−23.05 [−28.12, −17.97]|

**Keep minimum mismatch decoding.** Direct slot prediction reproduced 4056, 4061 and 4071 of 4096 training structures exactly but zero development languages. Mean correct slots fell from over 99.9% to 39.5–41.2%. All three fits warned of nonconvergence at the 80-epoch cap. The post hoc train replay shows a large generalization gap even with near-perfect training reconstruction. It cannot separate novel observations from novel structures. Split by canonical language, no separate topology holdout. Do not generalize to other generators.

Assistance corrected 40 classical failures and broke 40 successes. Mean length-64 agreement increased slightly in each block (A 85.5–86.8%, C 85.7–87.4%, B 53.0–54.3%). Only 524/768 targets were among minimum-loss candidates. No tie selector restricted to this set could recover the other 244. This diagnostic uses gold labels. Observations differ from R143, which used active queries. Next isolate the generalization gap by generating fresh observations of training structures under matched noise, keeping saved weights fixed.

## Costs and verification

Median acquisition plus validated decoding plus 64 length-64 executions ranged across seeds from 452–470 µs A, 410–429 µs B and 708–739 µs C. Shared observation time charged to each, order rotated, one timing per task per route. No inference-time generator calls after emitting a table. Every B output is a total four-state machine, including nonminimal or noncanonical machines, which were scored without repair. Classical setup including catalog and table through R128 exclusions took 3.689 s. Shared train data creation 0.407 s, model fitting 9.36–9.86 s each. B prediction requires only the saved network and encoding. Peak RSS 194332 KiB for the whole process, no per-arm RAM or energy inference. Xeon Platinum 8573C, uncontrolled clock, one thread, prediction batch one, training batch 128, float32 MLP, integer DFA. Python 3.12.14, NumPy 2.3.5, sklearn 1.8.0.

Dense audit independently reconstructed observations, minima, tie selection and network outputs from NPZ arrays. All 2304 routes passed. Equivalence checked on every binary word through length eight, sufficient because partition refinement on the eight-state disjoint union stabilizes within seven refinements. Shared R110 catalog. Audit us matrix rows min, median, max and columns acquisition, decode, execution, sum. Contrasts give mean fractional difference, bounds, gains and losses. Possible counts include the target among minima, unique counts singleton minima regardless of correctness. Meta contains training IDs, loss curves, versions and fit times. NPZ files store three weights then three biases. Use prior results and repository dependencies.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python experiments/faustus_minimal/dfa_reconstruction/r144.py /tmp/new144
python scripts/check_r144.py /tmp/new144
python scripts/r144_train.py /tmp/new144
```
