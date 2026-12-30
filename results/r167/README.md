# R167 · Stable bounded extraction — PASS for construction plus one batch

[Registration](../../research/R167.md), frozen 208f587. Synthetic development, R166 V policy with 12 fixed and 16 adaptive calls, 5% independent flips. Three disjoint blocks of 256 from 17173 eligible languages. V uses NumPy stable sort, F native full counting sort, B native bounded insertion. All returned identical initial shortlists, queries, answers, chosen IDs and 64 execution outputs. Exact recovery was 683/768. Dense replay passed and 1152 differential rankings passed, including tied, ascending and descending costs.

|Seed|Exact|Mean build µs V / F / B|Mean execution µs V / F / B|B/V mean total [paired 95%]|B/F mean total [paired 95%]|
|---|---|---|---|---|---|
|16701|228|6736 / 4474 / 2380|349 / 324 / 302|0.379 [0.346,0.413]|0.559 [0.509,0.613]|
|16702|227|6764 / 4388 / 2547|469 / 370 / 308|0.395 [0.357,0.437]|0.600 [0.540,0.668]|
|16703|228|7640 / 5154 / 2601|296 / 435 / 383|0.376 [0.344,0.409]|0.534 [0.481,0.590]|

Every B/V upper limit is below 0.5. The native control narrows the observed speedup to 1.67–1.87×. Use B for future construction comparisons. This does not demonstrate a twofold advantage over a strong teacher. All arms execute the same interpreter. Runtime scatter and uncontrolled CPU frequency limit causal inference. Holding execution at the pooled mean, projected V/B ratios are 2.44–2.69 for one batch, 1.10–1.13 for 100 and below 1.002 for 10000. Shared setup excluded. External answer latency would further dilute the savings.

## Why stable extraction preserves decisions

Scan catalogue IDs in ascending order. After each ID the buffer contains the best sixteen seen so far, or all if fewer, ordered by mismatch then ID. Once full, an incoming tie at the cutoff loses by ID. For a better entry, discard the previous worst and shift only strictly higher costs. This preserves the invariant including ties. The buffer stores 16 uint32 IDs (64 bytes) versus 56014 IDs (224056 bytes) for native full sorting. Both still read every cost and share the answer tables. Per scan with N catalogue entries, B takes at most O(16N) operations versus O(N+256) for F. Backend and constant costs matter.

## Reproduction and limits

Xeon Platinum 8573C, clock uncontrolled, Python 3.12.14, NumPy 2.3.5, GCC 14.2.0, integer CPU single thread, one task per batch, one rotated timing per arm. Build includes simulated acquisition through validation. Execution covers 64 length-64 strings. Shared setup through R128 exclusions 4.740 s plus archived R152 selection 0.301 s, packed codes 0.034 s and transpose 0.214 s. Two 28623154-byte answer arrays dominate the shortlist storage. Combined runner peak RSS 190292 KiB. No arm-specific memory or energy claim. Audit us matrices give min, median and max rows for build, execution and total. Ratio arrays give means ratio and limits. Use all archived inputs through R166.

Next test a packed answer representation against B with isolated memory accounting. Preserve exact ranking and charge unpacking and conversion before drawing deployment conclusions.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
tmp=$(mktemp -d)
cc -O3 -Wall -Wextra -shared -fPIC $d/r167.c -o "$tmp/r167.so"
python scripts/test_r167.py "$tmp/r167.so"
python $d/r167.py "$tmp/run" "$tmp/r167.so"
python scripts/check_r167.py "$tmp/run" > "$tmp/audit.json"
```
