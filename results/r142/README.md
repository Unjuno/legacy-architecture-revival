# R142 early calibration — UNCERTAIN

[Plan](../../research/R142.md), runner and checker f78156b. Synthetic development. Each seed has 256 targets outside the calibration set. Counts are exact languages. Paired differences in percentage points with 95% bootstrap intervals.

|Seed|Equal|Fitted|Known|Fitted minus equal|
|---|---:|---:|---:|---|
|14201|176|190|190|5.47 [1.56, 9.38]|
|14202|171|180|182|3.52 [−0.39, 7.42]|
|14203|169|170|176|0.39 [−3.52, 4.30]|

Fitting one flip probability on 1845 errors among 36864 archived R139 answers gave 5.00488%. Versus equal votes the fitted policy fixed 51 and broke 27. Mean length-64 agreement improved in all blocks. The known 5% control recovered eight more than fitting. This is channel estimation with a fixed acquisition rule. Neither generation nor teacher transfer was tested.

## Sensitivity and cost

The two weighted routes differed on 232 of 768 traces and 68 decoded IDs. Post hoc at each first divergence, recompute scores with exact integer weights by multiplying through by the common denominator raised to the largest gap. Only 123 pairs still picked different words. Flooring changed 112 known-rate picks and zero fitted picks on these selected prefixes. This does not estimate a full exact-policy accuracy difference. Test exact arithmetic on fresh targets before attributing the effect to calibration.

Archived fit and table creation took 115.8 ms excluding original R139 data collection. Shared setup through R128 exclusions took 4.243 s. Summed build and execution times for 768 tasks were 2.276 s equal, 3.336 s fitted before fit charge, 3.406 s known. No cost advantage for fitting over equal voting. The weighted paths recompute shortlist mismatches. The backend difference limits architecture claims. Execution uses identical classical DFA code. No power or separate RAM measurement. Xeon Platinum 8573C, Python 3.12.14, NumPy 2.3.5, uncontrolled clock, batch one, one thread, integer operations, rotated single measurements.

Dense replay verified the fitted counts, all 2304 routes, answers, outputs and backward agreement. Audit arrays give exact count, length-64 agreement and median construction and 64-string execution µs. Contrasts give difference, bounds, gains and losses. Cost arrays are minimum, median and maximum ms, overlap counts relative to fitted. Prior archived data required.

```sh
d=experiments/faustus_minimal/dfa_reconstruction
cc -O3 -shared -fPIC $d/r129.c -o /tmp/r142.so
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python $d/r142.py /tmp/r142.so /tmp/new142
python scripts/check_r142.py /tmp/new142
python scripts/r142_cost.py /tmp/new142
python scripts/r142_divergence.py /tmp/new142
```
