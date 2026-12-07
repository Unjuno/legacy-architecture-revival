# R86 marker passing vs R85 graph GNN: H3 confirmation

**Result: `H3_PASS_NARROW_SYNTHETIC_TASK`.** On this registered synthetic reachability workload and CPU backend, exact integer-bitset marker closure met the frozen quality and resource gates and exceeded the Q=256 steady full-path speed threshold by a wide margin. This is a narrow H3 result; it does not test H1, H2, language input, knowledge acquisition, or why any historical system failed.

## What was evaluated

The frozen R86 protocol compared the R84 exact Python-integer bitset marker with three already-trained R85 eight-round, width-64 directed GNN checkpoints. It generated 1,000 new 16-node theories (5 fixed clusters × 200) with 256 queries each: 128,000 unreachable negatives and 32,000 positives at each exact shortest proof depth 5, 6, 7 and 8. Seven fresh-process repeats covered Q=1/16/64/256; each route used batch-one query execution on CPU. The worker request boundary included sidecar and input read/parse, validation, selection, graph/tensor setup, closure/inference, response serialization and file write. The GNN model import/load and startup-inclusive process time were reported separately.

The independent input/gold audit passed: 256,000 labels matched stdlib BFS and a separate fixed-point marker; seed/RNG topology regeneration and hash-selected query reconstruction matched; no duplicate or isomorphic topologies were found against 4,000 earlier R84/R85 fit/dev graphs or within R86. Three distinct GNN outputs were independently replayed from checkpoint tensors in NumPy. All 9,436,000 repeated/subset predictions were internally consistent, and all 112 VmHWM/ru_maxrss pairs were measured within the registered tolerance.

## Results

| Measure | Marker | GNN seed 8517 | GNN seed 8529 | GNN seed 8543 |
|---|---:|---:|---:|---:|
| Q=256 accuracy | 100.000% exact | 99.9898% | 99.9734% | 99.9887% |
| Paired marker−GNN 95% CI (pp) | — | 0.0000 to +0.0270 | +0.0008 to +0.0668 | +0.0043 to +0.0207 |
| Q=256 peak worker RSS | 191,108 KiB | 387,992 KiB | 388,004 KiB | 387,992 KiB |
| Learned parameters | 0 | 87,169 | 87,169 | 87,169 |
| Checkpoint bytes | — | 359,996 | 359,996 | 359,996 |

At Q=256, the median amortized full-path time per theory was 1.280 ms for marker and 76.953 ms for the seed-macro GNN. The GNN/marker ratio was **58.20× (cluster-bootstrap 95% CI 56.52–59.40×)**. Directly observed whole-worker request times gave 58.20× mean (seven-repeat bootstrap 57.16–59.14×); startup-inclusive median worker time was 1.501 s marker and 78.509 s GNN seed macro. Corrected Q=256 throughput was 192,684 queries/s marker and 3,312 queries/s GNN seed macro. Each GNN seed has 348,676 parameter bytes (checkpoint files 359,996 bytes); marker has no learned checkpoint. 

The 95% intervals use 10,000 theory-cluster bootstrap replicates, resampling inside the five fixed 200-theory clusters. At Q=1 the speed ratio was 1.42× (95% CI 1.39–1.44); at Q=16 it was 9.42× (9.37–9.48); at Q=64 it was 27.87× (27.41–28.15). The registered primary Q=256 lower bound exceeded the 2× gate. The complete 112-worker timing stage took 0.651 h, below the 12 h cap.

The first frozen verifier run failed while serializing tuple report keys; a second output-only attempt caught mixed string/integer keys. Both failures and exact diffs are preserved in `verification_correction001/`. `verify_h3_corrected002.py` then completed the unchanged replay, bootstrap and decision logic. A post-run review also found the original descriptive QPS fields treated nanoseconds as seconds; `report.json` is preserved and the corrected-throughput copy is `report_corrected.json`. These output-format/unit corrections do not change the accuracy, time ratios, confidence intervals or H3 decision. Their scripts, manifests and checksums are included.

## Interpretation and limits

The evidence supports a conditional execution advantage for exact bitset closure on small, fully structured 16-node reachability graphs with repeated query batches. It says nothing about converting natural language into a semantic graph, acquiring or maintaining knowledge, or performance on larger/different graph distributions. The GNN already generalized above 99.97% from R85 training at depths 1–4 to this held-out depth-5–8 set; marker improved accuracy by only 0.01–0.03 percentage points while using about half the worker RSS. The result is not evidence that historical FAUSTUS or other marker-passing systems were limited only by representation quality.

H1 and H2 remain untested. R84's MLP failure cause remains unresolved. The overall research goal remains **ACTIVE**; next research should return to the source-audited FAUSTUS semantic-reasoning line and explicitly test whether modern structure acquisition can feed a lightweight symbolic runtime, with a competent non-neural comparator and language-to-structure costs included.

See [`report_corrected.json`](report_corrected.json), the preserved original [`report.json`](report.json), [`data_audit.json`](data_audit.json), raw predictions/timings and checksums under [`benchmark/`](benchmark/), the code/data lock in the R86 package, and [`manifest.json`](manifest.json). Reproduction command and environment are in [`experiments/r86_marker_gnn_h3/README.md`](../../experiments/r86_marker_gnn_h3/README.md) and [`environment.json`](environment.json).
