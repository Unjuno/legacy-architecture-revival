# R161 · Fewer votes did not save time — FAIL

[Registration](../../research/R161.md), frozen 6e1e4d2. Synthetic development with 10% independent flips and 40 calls. All three arms returned identical traces, catalogue IDs and outputs on 768 draws (705 exact). Dense replay passed all 2304 routes. Differential tests passed every separator width 0–511 including forced ties and the no-option sentinel.

|Seed|Columns retained|Mean build ms NumPy / dense C / sparse C|Sparse / dense build [paired 95%]|Mean build plus 64 executions ms in same order|
|---|---|---|---|---|
|16101|18.43%|7.214 / 5.776 / 6.368|1.102 [1.049,1.159]|7.460 / 6.013 / 6.591|
|16102|18.98%|6.911 / 5.669 / 5.885|1.038 [0.974,1.106]|7.207 / 5.891 / 6.126|
|16103|19.02%|7.034 / 5.664 / 5.965|1.053 [0.996,1.113]|7.323 / 5.900 / 6.199|

All lower limits exceed 0.90. Only the first excludes parity. Native dense reduced mean build time 18.0–19.9% relative to NumPy. This descriptive backend effect includes different temporary allocations and dispatch. Keep native dense as a control. The deployed DFA interpreter is unchanged.

## Post hoc vectorization diagnostic

GCC reported vectorization at r161.c line 17 (dense accumulation). On synthetic contiguous 128-row inputs, median ns per kernel call including ctypes were:

|Separating columns|Default dense|Default sparse|Vectorization disabled dense|Disabled sparse|
|---|---|---|---|---|
|8|4907|1740|33463|1674|
|96|4747|7206|42104|6762|
|256|5101|17992|37515|17332|
|511|5481|48385|40388|47861|

[Raw timings](vector.json) use suffix 0 for dense and 1 for sparse, 21 randomized rounds of 100 calls per width, seed 16104. At 96 columns the ranking reversed. The compiler switch affects the entire kernel. Repeated hot rows omit real shortlist gathering and cannot identify an optimal routing threshold. At eight columns sparse won even with vectorization. Next compare a width-dependent switch with dense on fresh traces before adopting it.

## Reproduction

Full archived inputs through R160. Xeon Platinum 8573C, uncontrolled clock, Python 3.12.14, NumPy 2.3.5, GCC 14.2.0, one CPU thread, task batch one, rotated single timings. Binary uint8 input, exact uint16 native counts vs int32 NumPy. Setup through R128 exclusions 3.910 s plus shared archived panel selection 0.301 s. Answer simulation included. RAM, power and external latency unmeasured. Audit us matrices give minimum, median and maximum rows for build, execution and total. Ratio arrays give point and limits.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
tmp=$(mktemp -d)
cc -Wall -Wextra -O3 -shared -fPIC $d/r129.c $d/r161.c -o "$tmp/r161.so"
python scripts/test_r161.py "$tmp/r161.so"
python $d/r161.py "$tmp/r161.so" "$tmp/run"
python scripts/check_r161.py "$tmp/run" > "$tmp/audit.json"
cc -O3 -fopt-info-vec-optimized -c $d/r161.c -o "$tmp/v.o"
cc -O3 -fno-tree-vectorize -shared -fPIC $d/r129.c $d/r161.c -o "$tmp/scalar.so"
python scripts/r161_vector.py "$tmp/r161.so" "$tmp/scalar.so" > "$tmp/vector.json"
```
