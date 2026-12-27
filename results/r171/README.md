# R171 · Executing the same recovered function — UNCERTAIN

[Registration](../../research/R171.md), frozen c064695. Synthetic H3 representation pilot. Reuse 768 R170 F machines with fresh queries. D stores eight uint8 destinations and one mask (9 bytes). N stores two float32 4×4 matrices plus a four-element readout (144 bytes). S uses a one-hot state bit as a sparse lookup index (19 bytes including unused positions). Sizes exclude shared code and buffers. No learned weights or teacher comparison in this cycle.

Each N row is the one-hot successor of the corresponding state under that input. Starting from state zero, multiplication therefore yields exactly one active unit after every symbol by induction. The final dot product reads its acceptance bit. The checker verified all rows and masks, reconstructed the input batches and checked all outputs. The runner checked each native call against the interpreter, 41472 calls across lengths 16, 64 and 256. Equal execution semantics do not ensure correct reconstruction of the original target.

|Seed|Target accuracy at length 64|Mean µs D / N / S per 64 strings|D/N [paired 95%]|D/S [paired 95%]|
|---|---|---|---|---|
|17101|97.06%|10.64 / 36.31 / 8.89|0.293 [0.178,0.493]|1.196 [0.734,1.940]|
|17102|98.58%|9.94 / 33.39 / 8.13|0.298 [0.200,0.449]|1.222 [0.892,1.665]|
|17103|97.56%|18.86 / 29.10 / 14.50|0.648 [0.332,1.109]|1.301 [0.609,2.561]|

The third block misses the twofold upper-bound criterion. No D/S interval excludes parity. Keep both sparse controls. The data cannot establish a general advantage over lightweight learned networks. Next compare an independently trained predictor given the same noisy observations and measure CPU and wall time over longer timed batches.

[Post hoc sensitivity](sensitivity.json) averaging per-task medians gives D/N 0.351–0.357 and D/S 0.934–0.938. Nine D, 27 N and five S measurements exceeded 1 ms at length 64. Their cause is unknown. The primary analysis retains every measurement. No median-based reclassification.

## Accounting

Native timing starts from contiguous valid ASCII input, includes ctypes dispatch, symbol decoding and writing 64 output bytes. Data generation, model conversion and correctness scoring are separate. Six permutations per task and length, shuffled. Single CPU thread, Xeon Platinum 8573C, uncontrolled clock, GCC 14.2.0 -O3, Python 3.12.14 and NumPy 2.3.5. N uses four-lane float vectors. No isolated peak RSS or energy measurement. Projecting shared archived R170 F mean construction plus measured conversion and execution gives N/D ratios of 1.01–1.02 at one length-64 batch and 1.54–3.37 at 10000. These combine runs and exclude common preprocessing. Audit range_ns lists minimum, median and maximum, ratios give point and limits.

The first launch omitted the shared library argument and exited before sampling. Reproduction requires R170 paired files.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
tmp=$(mktemp -d)
cc -Wall -Wextra -O3 -shared -fPIC $d/r171.c -o "$tmp/lib.so"
python $d/r171.py "$tmp/run" "$tmp/lib.so"
python scripts/check_r171.py "$tmp/run" > "$tmp/audit.json"
python scripts/r171_sensitivity.py "$tmp/run" > "$tmp/sensitivity.json"
```
