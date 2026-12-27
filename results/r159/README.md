# R159 · Observation budget at 10% noise — UNCERTAIN

[Registration](../../research/R159.md) and code frozen at f38524b. Synthetic development, 768 draws (761 unique languages), 24,789 eligible. The R158 transcript count on this smaller pool bounds expected recovery at 63.83% with 25 calls and 71.92% with 26. In practice 26 recovered only 52.47%. This gap includes slack in the unrestricted bound.

|Calls|Exact by seed 15901–3|Recovered|Gains / losses vs 24|Length-64 agreement|Median ms|Sum s|
|---|---|---|---|---|---|---|
|24|98 / 127 / 109|334/768|0 / 0|85.55%|3.773|3.146|
|26|118 / 146 / 139|403/768|89 / 20|88.00%|4.043|3.424|
|32|179 / 188 / 183|550/768|222 / 6|93.69%|6.172|4.967|
|40|230 / 231 / 230|691/768|358 / 1|98.06%|9.141|7.297|

At 32 the three Wilson 95% intervals are 64.04–75.21%, 67.71–78.47%, 65.67–76.67%. None resolves the registered 70% threshold. Paired gains over 24 are clear (bootstrap lower limits 25.78, 18.36, 23.05 pp). Forty is a descriptive high-quality reference. Extra noisy answers can undo correct choices. Next compare an R138 gap-four stop to fixed 40 under this higher noise, counting premature errors separately. No transfer or teacher speed claim.

Times include simulated acquisition, construction and 64 length-64 executions per task. Shared initialization through R128 exclusions took 4.376 s plus archived 0.301 s panel selection once. Real answer latency is unknown. For a constant additional delay in seconds per answer, add that delay times 768 times calls to each sum. Verification and scoring are offline and untimed. One rotated timing per route on Xeon Platinum 8573C, uncontrolled frequency, one CPU thread, batch one, integer online, Python 3.12.14 and NumPy 2.3.5. RAM and energy unmeasured.

Dense replay passed all 3072 routes including nested traces, backward counts and sampled outputs. Audit us rows are minimum, median and maximum for build, execution and total. vs24 contains mean difference, limits, gains and losses. Aggregate table pools draws descriptively. Use a checkout with all prior results.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
tmp=$(mktemp -d)
cc -O3 -shared -fPIC $d/r129.c -o "$tmp/r159.so"
python $d/r159.py "$tmp/r159.so" "$tmp/run"
python scripts/check_r159.py "$tmp/run" > "$tmp/audit.json"
```
