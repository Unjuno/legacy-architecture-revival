# R153 exact ceiling for each frozen R152 panel — FAIL

[Registered derivation](../../research/R153.md). Uniform prior on 29344 eligible four-state languages. The selected 24 questions produce only 21701 distinct noiseless answer patterns. Even a decoder told which languages are eligible cannot reach 60% expected recovery with these questions at independent 5% answer flips.

|Fixed words|Distinct clean patterns|Optimum clean|Optimum noisy|
|---|---:|---:|---:|
|Selected|21701|73.95%|50.78%|
|Uniform 15201|16874|57.50%|40.41%|
|Uniform 15202|14689|50.06%|34.80%|
|Uniform 15203|17150|58.44%|40.48%|

These are exact population calculations rounded for display. They are not upper bounds on a particular sample, on other panels or on adaptive policies. R152's actual selector searches the full catalog. The gap between measured recovery and this bound cannot all be assigned to implementation error. This result rules out decoder-only improvements reaching the stated threshold under this observation model. Next keep a fixed prefix and use the remaining questions adaptively.

The distance transform starts at zero on each clean signature and 25 elsewhere. For each bit it relaxes both directions across that coordinate, adding one for a flip. A second pass verifies the zero set and that every positive distance equals one plus the smallest adjacent distance. Descent constructs a path of that length and the edge inequality excludes any shorter path. Additional checks enumerate all strings in small instances, verify the one-flip neighborhood and brute-force 64 sampled distances per panel. Histogram entries count transcripts by minimum distance starting at zero. bounds.json stores exact fractions. This is a diagnostic enumeration only, with uint8 distances and Python integer probability numerators. Same R152 dependencies and prior archives.

```sh
OPENBLAS_NUM_THREADS=1 python scripts/r153.py
```
