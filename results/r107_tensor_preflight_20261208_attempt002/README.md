# R107 shape-only CPU operator preflight — attempt 002

Status: **EXPLORATORY / NOT PREREGISTERED; inference-shaped operator path only.** No R107 graph record, real query instance, label, checkpoint, trained model, or architecture comparison was created. Deterministic index tensors were used only to exercise the proposed sparse gather/index-add tensor shapes; they encode no semantic path and were not saved as a graph dataset.

## Reproduction

```sh
python scripts/preflight_r107_tensor_ops.py --batch-sizes 1 --output results/r107_tensor_preflight_20261208_attempt002/replay.json
```

The runner refuses to overwrite an existing path. Timing samples will vary, but shapes and operations are fixed. Environment: Python 3.12.14, PyTorch 2.6.0+cpu, AMD EPYC 9V74, 5 CPUs visible to container, one CPU thread and one PyTorch intra/inter-op thread. No network, GPU, paid service, data corpus, or model checkpoint was used.

## Procedure and results

This attempt addresses attempt 001's batch-4-only limitation: the serving design measures each graph independently, so this run uses batch size 1. Two warmups and five measured repeats cover 80 nodes, 12 relation channels, width 64, eight layers, input width four, and candidate sparse/dense fact-count shapes 160/640. It executes input projection, eight relation projection/gather/index-add/residual/LayerNorm/ReLU layers, and query gather plus the 192→128→6 head. Tensors contain deterministic arithmetic patterns. It does not parse or build graph inputs, run the marker, serialize output files, load a checkpoint, or train.

| Density shape | Q | Median operator time per graph (ms) | Slowest of 5 repeats (ms) |
|---|---:|---:|---:|
| Sparse | 1 | 1.736 | 1.773 |
| Sparse | 16 | 1.722 | 1.942 |
| Sparse | 64 | 1.762 | 1.922 |
| Sparse | 256 | 1.735 | 1.774 |
| Sparse | 1,056 | 3.190 | 4.076 |
| Dense | 1 | 2.010 | 2.029 |
| Dense | 16 | 2.000 | 2.017 |
| Dense | 64 | 2.111 | 2.341 |
| Dense | 256 | 2.214 | 2.524 |
| Dense | 1,056 | 3.760 | 4.776 |

The slowest-of-five column is not a tail estimate. Process high-water RSS was 212,448 KiB (~207.5 MiB) across all ten cells; `/proc/self/status` and `getrusage` agreed. It includes PyTorch and all tensors and is not per-route application RSS.

Attempt 001 was batch size 4 and is retained in its own directory; these numbers are not pooled. Batch 1 is closer to the registered per-graph request, but the measurements remain tensor-only and do not establish end-to-end feasibility. In particular, timing omits graph parsing, true relation-feature construction, the classical marker executor, serialization, process/checkpoint load, and the full route input/output contract. Do not infer a marker/GNN speed ratio or a 2× architecture result.

### H / T / D / C / U

- **H:** The proposed inference-shaped GNN operator path executes on the available CPU at batch one with moderate process memory.
- **T:** Measure the eight-layer operator shapes at batch one for two edge-count shapes and Q in `{1,16,64,256,1056}` using two warmups and five repeats.
- **D:** All ten cells returned timing samples; Q=256 medians were 1.735 ms sparse-shape and 2.214 ms dense-shape per graph; process HWM was 212,448 KiB. These are descriptive observations only; no preregistered resource threshold, PASS, or FAIL is claimed.
- **C:** The regular index patterns do not reproduce real graph relation degrees or scatter contention; batch one operator time is not complete-route time.
- **U:** No R107 data, labels, prediction, or quality outcome exists. Full route, marker comparison, and training/backprop compute remain unmeasured.

## Artifacts

- Raw JSON: `report.json`
- Runner: `scripts/preflight_r107_tensor_ops.py`
- SHA-256 manifest: `SHA256SUMS`
