# R173 · Full-context learned recurrence — PASS against N

[Protocol](../../research/R173.md), frozen runner cc91e79. Synthetic H3 pilot conditional on R170's 768 tasks. All read the same 49152 fresh length-65 strings. D uses the indexed DFA recovered by catalogue search. N independently learns four-state probabilities from the same 28 noisy observations. H compiles N by choosing each most probable successor and thresholding the readout. All have the same state count. D has a deterministic minimal grammar prior and selected the shared queries. N has no catalogue access.

|Seed|Accuracy D / N / H (%)|Mean µs D / N / H per 64|D minus N pp [97.5%]|D/N time [97.5%]|
|---|---|---|---|---|
|17301|97.14 / 81.13 / 78.70|11.28 / 34.50 / 10.96|16.01 [13.51,18.50]|0.327 [0.280,0.382]|
|17302|98.48 / 82.37 / 80.40|10.48 / 30.21 / 11.15|16.11 [13.78,18.56]|0.347 [0.300,0.404]|
|17303|97.64 / 82.31 / 80.43|11.64 / 29.29 / 9.20|15.33 [13.06,17.68]|0.397 [0.339,0.468]|

D met both registered gates against N. Against H it retained accuracy but had no consistent speed advantage. D and H use the same native function. This separates two effects: execution format drives much of the speed difference, while structure acquisition matters for accuracy. H lost 2.09 points overall against N, exceeding a one-point transfer tolerance descriptively. No strong teacher or peak memory gate was tested. This result does not establish general H3 superiority or H2. Next compare N with multiple optimization restarts selected only on observation loss, holding the execution budget fixed, to test whether poor optimization explains the gap.

## Learning and accounting

Starting from state zero, N updates a four-entry probability vector with one of two row-stochastic matrices selected by each byte, then thresholds the expected acceptance probability at 0.5. Before rounding it can approach deterministic transitions arbitrarily closely on a fixed horizon. Fitting uses 240 Adam updates per task with no shared parameters. The 256 independent fits per block are vectorized together. Amortized training cost was 12.13–12.90 ms per task. This is throughput accounting, not single-task training latency. D/H parameter payloads are 9 bytes vs N 144 bytes. Audit projections charge archived R170 F construction to all as common upstream work, then conversion or fit plus execution. At 100 batches D projects 2.95–3.12 ms, N 17.01–18.25 ms, H 15.02–15.94 ms. Shared preprocessing excluded.

Xeon Platinum 8573C, uncontrolled clock, Python 3.12.14, NumPy 2.3.5, GCC 14.2.0, one CPU thread. Float64 training, float32 four-lane network execution, byte tables. Timed from contiguous ASCII through output including ctypes. Six shuffled orders, 16 calls per timed group, last output checked each group. Audit ns gives mean elapsed and thread CPU per batch. Wall ranges are minimum, median and maximum of group averages. No energy or isolated RSS measurement. No independent task-family holdout.

## Verification

Independent vectorized trajectory replay verified all predictions and hard conversions. Central finite differences gave maximum absolute gradient discrepancy below 7e-12. Refitting the first eight tasks of each block without the other 248 reproduced all 24 float32 models exactly. Use archived R170 paired files.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
tmp=$(mktemp -d)
cc -Wall -Wextra -O3 -ffp-contract=off -shared -fPIC $d/r171.c $d/r173.c -o "$tmp/lib.so"
python $d/r173.py "$tmp/run" "$tmp/lib.so"
python scripts/check_r173.py "$tmp/run" > "$tmp/audit.json"
python scripts/refit_r173.py "$tmp/run"
```
