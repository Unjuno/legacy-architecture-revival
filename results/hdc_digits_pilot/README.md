# HDC digits pilot — historical archive

Original experiment files were transferred byte-for-byte from the earlier container experiment. They are not a new GitHub-side run. Seeds 11, 22, 33 share one test split (450 examples per seed).

| System | Accuracy (%) | Noise (%) | Shift (%) | Model bytes | Batch 1 (µs) | Batch 128 (µs/batch) |
|---|---:|---:|---:|---:|---:|---:|
| Raw HDC | 85.26 | 45.93 | 25.70 | 132480 | 12.03 | 310.65 |
| Teacher + HDC | 96.44 | 90.67 | 36.22 | 255680 | 309.90 | 5189.08 |
| Distilled MLP + HDC | 96.07 | 91.93 | 47.26 | 121472 | 18.54 | 315.65 |
| Transformer | 96.67 | 89.78 | 36.15 | 158056 | 273.49 | 4663.10 |
| Plain MLP + HDC | 92.96 | 84.96 | 50.74 | 121472 | 17.26 | 302.20 |
| Plain MLP | 96.37 | 92.44 | 52.30 | 23848 | 7.99 | 35.62 |
| Distilled MLP | 97.78 | 93.26 | 48.52 | 23848 | 7.80 | 38.38 |

Accuracy: mean across three seeds. Model bytes and latency: median across seed-level values. Each latency value is the median of seven timed blocks following warmup. CPU-only, one thread, FP32, packed binary class prototypes; teacher PyTorch 2.10.0+cpu, NumPy 2.3.5, sklearn 1.8.0, Python 3.13.5. CPU model AMD EPYC 9V74 was reported in the prior experiment but is not recorded in the original JSON. Fixed clock was not established. Bytes are persistent model/array bytes, not peak RAM. Energy and peak RSS unmeasured.

The raw HDC versus learned-feature comparisons are consistent with a representation bottleneck. The distilled MLP alone achieved higher observed accuracy with fewer bytes and lower observed latency than the HDC alternatives. The historical test split is already inspected. No general-purpose reasoning equivalence or confirmatory noninferiority is established.

Audit with `python scripts/verify_hdc.py results/hdc_digits_pilot`. See SHA256SUMS for the original artifact hashes (run `sha256sum -c results/hdc_digits_pilot/SHA256SUMS` from repository root).
