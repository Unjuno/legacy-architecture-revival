# R158 · Noise shift — UNCERTAIN

[Protocol](../../research/R158.md), frozen at 4616387. Synthetic four-state DFA development, 256 targets per seed. Each route spends 12 initial and 12 adaptive membership queries. Counts below require equivalent languages. Intervals are paired 95% bootstrap limits in percentage points.

|Seed|Selected / random / length matched at 5%|Same at 10%|10% selected minus random|10% selected minus matched|
|---|---|---|---|---|
|15801|185 / 156 / 190|108 / 92 / 111|6.25 [0.78,11.72]|−1.17 [−5.86,3.52]|
|15802|191 / 170 / 178|115 / 93 / 104|8.59 [3.52,13.67]|4.30 [−0.39,9.38]|
|15803|200 / 175 / 183|111 / 100 / 104|4.30 [−0.78,9.77]|2.73 [−1.95,7.42]|

At 10%, switching from random to selected rescued 95 and lost 46, leaving 627 unchanged. The third interval crosses zero. Matching lengths reduced the descriptive advantage to 15/768 and reversed its sign in one block. All random contrast shifts across rates include zero. Blocks can overlap. These results isolate neither historical causes nor any benefit of generation.

## Post hoc information limit

Under a uniform prior over the 25,546 eligible languages and independent 10% flips, even an unrestricted adaptive binary question policy has expected exact recovery at most 60.32% (rounded) at 24 calls. At 25 and 26 calls the ceilings are 63.43% and 71.21%. Thus 26 calls are necessary for 70%, with sufficiency open. Fixing the R152 first twelve questions lowers the 24-call ceiling to 56.72% at 10% noise versus 86.77% at 5%. Observed selected recovery was 43.49% and 75.00%. The gap includes relaxation slack.

For integer query count n, each target and binary error vector induces one transcript conditional on the policy's independent random coins. A transcript can recover at most one target and hence one error vector. Sum the largest 2^n joint probabilities, with each vector of integer weight j in [0,n] contributing 9^(n−j)/(25546 × 10^n). R155 applies the same count separately within each fixed prefix transcript. All quantities are dimensionless. Extra target-specific side information or correlated noise changes the argument. See [counts](bounds.json). Next test additional calls against the same decoder before training another generator.

## Replay

The first launch stopped before sampling due to sparse checkout missing R122. Restore all tracked inputs through R157. Dense replay passed 4,608 paths, checking queries, outputs and backward agreement. R155 default output matched its archive. Single CPU thread, Xeon Platinum 8573C, uncontrolled clock, Python 3.12.14, NumPy 2.3.5, integer execution, batch one. Setup through R128 exclusions took 4.768 s. Reuse of the panel adds the R152 offline cost (0.301 s) once. At 10% selected median build plus 64 executions was 3.45, 3.45 and 3.80 ms versus random 3.61, 3.47 and 3.70 ms. No consistent speedup. One rotated timing per task and route, no RAM or power measurement. Audit time matrices give minimum, median and maximum rows for build, execution and total in microseconds. Contrasts list mean, limits and where applicable gains and losses.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
tmp=$(mktemp -d)
cc -O3 -shared -fPIC $d/r129.c -o "$tmp/r158.so"
python $d/r158.py "$tmp/r158.so" "$tmp/run"
python scripts/check_r158.py "$tmp/run" > "$tmp/audit.json"
python scripts/r155.py --r158 | diff results/r158/bounds.json -
```
