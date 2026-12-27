# R225 · Exact shortlist replay

[Protocol 4c2654d](../../research/R225.md) · H02 **UNCERTAIN** for V. Synthetic fixed R222 inputs, no new test of generalization. Every timed and instrumented call returned the archived SHA-256 for the ordered 1,024 records (loss, ten transition bytes, acceptance mask). The combined arm is exploratory.

| Seed | B summed ms | V/B [paired 95%] | C/B | VC/B |
|---|---:|---:|---:|---:|
|22201|422.35|0.873 [0.818, 0.932]|0.866|0.670|
|22202|364.21|0.863 [0.798, 0.934]|0.876|0.686|
|22203|360.13|0.848 [0.790, 0.912]|0.822|0.675|

B uses R222 on R223's direct index. V evaluates 32 masks together and skips scalar iteration over uncompetitive entries. A later tie cannot displace a full prefix in catalogue order. C uses the fact that every observation ends in one state. Across five states, zero counts minus one counts sum to 40 minus twice the number of positive labels. Subtract the first four differences to recover the fifth. Byte differences fit in [-40,40]. VC does both.

Work triples in [runs](runs.jsonl) count surviving topologies, valid masks there and scalar mask visits. V reduces the last from 43,062,554 to 2,679,950 across blocks. It still computes invalid lanes and reads the same endpoint data. Scalar visit savings overstate elapsed savings. All primary upper bounds exceed 0.90. Clock and scheduling variation across jobs is outside the task bootstrap.

[Summary](summary.json) reports min, median and max of task medians in ns. Five randomized rounds per trace after block warmup. Batch one, single thread, uncontrolled clock, GCC 14.2.0 AVX2 integer backend. Times include allocation, ctypes, scan and byte serialization, exclude digest checking, trace acquisition and the shared 1.031 s index build. [Environment](meta.json) includes combined process peak, unsuitable for per-arm RAM claims. No energy, teacher comparison or H1–H3 decision. Next test VC in a fresh complete acquisition-to-deployment comparison including learned proposals and direct generation.

## Reproduce from root

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
g++ -std=c++17 -O3 -Wall -Wextra -mavx2 -mpopcnt -shared -fPIC "$d/r225.cpp" -o "$p/search.so"
python "$d/r225.py" "$p/run" "$p/search.so"
python scripts/r225_analysis.py "$p/run"
python scripts/test_r225.py "$p/search.so"
python scripts/test_r222.py "$p/search.so"
```

Both tests passed including 48 comparisons to unpruned R185 on repeated words and ties, 16 malformed traces and an invalid mode in the new test. Rebuilt library and repeated analysis of archived timings matched byte for byte.
