# R129 candidate extraction

**PASS for 128-voter construction time** on the [registered replay](../../research/R129.md) frozen at dff0249. All 9,216 timed executions matched their corresponding R128 question and answer sequences and selected IDs. This covers 768 development rows, four arms and three repetitions. The checker also passed 200 byte decoding and capacity fixtures.

|Seed|128 old ms|128 bounded ms|Median paired speedup [95% CI]|Extraction share old → bounded|Bounded 128 time / 32 time|
|---|---:|---:|---|---|---:|
|12801|6.334|2.235|2.76 [2.62,2.91]|70.4% → 21.8%|1.41|
|12802|7.014|2.628|2.72 [2.59,2.91]|69.3% → 21.2%|1.26|
|12803|6.237|2.236|2.71 [2.58,2.87]|70.5% → 22.0%|1.36|

The native loop stops at capacity. Integer to byte conversion still materializes each visited bucket. Smaller committees alone miss the twofold target even after interleaving. Prefer the bounded 128 route as a quality reference. This experiment jointly changed the scan and backend. It establishes a local implementation improvement during noisy acquisition. Deployment inference, transfer from a high-performance model and H2/H3 remain open.

Each JSONL row stores task key and three [total ns, extraction ns] pairs per arm. The audit reports medians of task medians in ms and median task shares. Ratio entries are median paired ratios and task bootstrap limits. Timers include conversion and foreign calls. Setup 3.11 s and compilation excluded. Combined CPU 42.77 s and RSS 158588 KiB across arms in one process. Batch one, single thread, integer buckets, int32 votes, uncontrolled clock, cc 14.2.0. See [host](../r129-host.txt). Use R110 dependencies and archived R128 files from root with fresh output paths.

```sh
cc -O3 -shared -fPIC experiments/faustus_minimal/dfa_reconstruction/r129.c -o /tmp/r129.so
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python experiments/faustus_minimal/dfa_reconstruction/r129.py /tmp/r129.so /tmp/new129
python scripts/check_r129.py /tmp/r129.so /tmp/new129
```
