# R192 · Learning when to request more answers

[Protocol](../../research/R192.md) 0b04193. **H06 UNCERTAIN. Keep likelihood allocation for this workload.** Learning from 768 previous tasks changed only two of the 96 selected slots and missed one recovery (19202098). Both arms started at 325 correct, used 768 extra calls and incurred zero reversals. L recovered 41 and ridge 40. Extending all 384 tasks recovered 368 exact languages in total. Eight targets were outside the shortlist.

|Seed|L exact|Ridge exact|Ridge minus L 95% interval, pp|Shared selections|
|---|---:|---:|---:|---:|
|19201|122|122|0 to 0|31|
|19202|122|121|−1.56 to 0|31|
|19203|122|122|0 to 1.56|32|

Expected and realized counts agree. The observed difference was −0.26 pp. Resampling can move the selection boundary even when original selections coincide. One upper bound reaches the one-point threshold, preventing FAIL. Sparse disagreements and the degenerate first interval preclude an equivalence claim.

## What changed and what it cost

The [R190](../r190/README.md) synthetic acquisition path, frozen 1024 candidates and 11-byte DFA executor are unchanged. Only the allocator learns. Ridge receives all loss-derived features listed in the protocol, including the normalized L score, and extra offline supervision from R190 and R191. The seven slopes and intercept occupy 64 bytes in float64. A separate augmented least-squares solve verified the coefficients. No generative model runs here. No H2/H3 test.

|Seed|L ranking ms, median [range]|Ridge ranking ms, median [range]|
|---|---|---|
|19201|0.336 [0.276, 2.789]|1.012 [0.837, 6.276]|
|19202|0.305 [0.277, 3.658]|1.023 [0.798, 7.074]|
|19203|0.603 [0.494, 4.395]|1.201 [1.045, 7.067]|

Each block uses one warmup and 31 alternating paired measurements from int64 losses through selection, excluding shared permutation. Both use the same integer lookup for L, replacing earlier repeated powers. Summed block medians plus recorded selected extensions cost 29.42 ms for L and 31.42 ms for ridge, on top of 3.742 s common scan and first extension. This reconstruction excludes shared setup (3.394 s plus index and panel), initial observations, file handling and evaluation. It is conditional on this machine and simulated oracle.

Archived training scans and extensions took 6.935 s across earlier runs, excluding setup and labeling checks. Reusing those records took 164.52 ms to load and check and 20.92 ms to extract features and fit once. Even if archived observations are free, neither observed quality nor recurring time favors ridge, so there is no measured payback. Acquisition peak RSS 282976 KiB excludes separate analysis. Single-thread CPU construction, batch one, ranking batch 128, uncontrolled clocks, GCC 14.2, versions in meta.json.

## Linux replay

```sh
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
g++ -std=c++17 -O3 -Wall -Wextra -mpopcnt -shared -fPIC "$d/r185.cpp" "$d/r186.cpp" -o "$p/search.so"
python "$d/r192.py" "$p/run" "$p/search.so"
python scripts/check_r190.py "$p/run"
python scripts/r192_analysis.py "$p/run"
for i in 190 191; do python scripts/r190_analysis.py results/r$i | cmp - results/r$i/audit.json || exit; done
```

Independent replay checked all traces, candidate hashes, losses and equivalence. Both earlier analyses reproduced byte for byte after factoring cutoff probabilities. Next target the larger upstream bottleneck by testing candidate regeneration after 48 answers against frozen-pool reranking with identical observations and measuring the added scan cost.
