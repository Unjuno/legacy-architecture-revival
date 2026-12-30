# R107 shape-only CPU tensor preflight — attempt 001

Status: **exploratory operator preflight; not preregistered.** No R107 graph, real query instance, labels, checkpoint, trained model, or architecture comparison was created. The script creates regular synthetic index tensors solely to exercise gather/index-add at proposed shapes. The index patterns contain no semantic paths and were not saved as data. This does not estimate complete graph-to-answer latency.

## Reproduction

```sh
python scripts/preflight_r107_tensor_ops_attempt001.py --output results/r107_tensor_preflight_20261208_attempt001/replay.json
```

The companion runner refuses to overwrite an existing output. The exact runner file used for this first exploratory invocation was not hashed at the time; the retained companion script re-expresses the same batch-4 tensor shapes and operators, but is not claimed as a byte-identical rerun of that original invocation. Timing samples would vary in any case. This source-capture gap is specific to attempt 001. The attempt ran on Python 3.12.14, PyTorch 2.6.0+cpu, AMD EPYC 9V74 with 5 CPUs visible to the container. CPU and PyTorch intra/inter-op threads were each set to one. No network, GPU, paid service, dataset, or model checkpoint was used.

## Procedure and measurements

Two deterministic warmups and five timed repeats per shape covered batch size 4, 80 nodes, 12 relation channels, width 64, eight layers, and sparse/dense edge-occurrence shapes derived from 160/640 primitive-fact counts. Inputs and weights were filled with simple arithmetic patterns, not random values. Each cell ran node projection, eight relation-projection/gather/index-add/residual/LayerNorm/ReLU layers, then symmetric query gathers and the 192→128→6 head. It did not parse graph files or construct semantic features.

| Density shape | Q | Median operator time per graph (ms) | Slowest of 5 batch timings (ms) |
|---|---:|---:|---:|
| Sparse | 1 | 1.493 | 7.885 |
| Sparse | 16 | 1.399 | 6.122 |
| Sparse | 64 | 1.427 | 5.876 |
| Sparse | 256 | 2.003 | 11.202 |
| Sparse | 1,056 | 2.854 | 13.230 |
| Dense | 1 | 1.900 | 10.339 |
| Dense | 16 | 1.760 | 10.626 |
| Dense | 64 | 1.854 | 8.022 |
| Dense | 256 | 2.069 | 9.120 |
| Dense | 1,056 | 4.073 | 18.196 |

Five repeats are too few for a stable tail-latency estimate; the last column is simply the maximum observed batch time, not a reliable p95. Process high-water RSS was 222,792 KiB (~217.6 MiB) after all cells. It includes the Python/PyTorch process and all tensors and is not per-route RSS. The same value came from `/proc/self/status` and `getrusage` in this process.

## Interpretation and limits

The Q=256 operator cell took about 2.0–2.1 ms per graph at batch 4. This is an initial CPU kernel observation only. It excludes graph-file parsing, true graph construction, the marker executor, output serialization, process/checkpoint load, training/backpropagation, and all semantic/query correctness. It does not support a marker-vs-GNN speed ratio, full-route 2× decision, model-quality claim, or final compute-budget pass. The timed indices are regular patterns; real graph degree/relation distributions may alter scatter cost. Do not use these numbers as R107 benchmark results.

### H / T / D / C / U

- **H:** The proposed GNN tensor operators can execute at the candidate shapes on the available CPU.
- **T:** Ran the 8-layer shape-only operator path for two density shapes, five Q sizes, two warmups and five repeats; measured operator time and process RSS.
- **D:** All 10 cells returned timing samples; observed process HWM was 222,792 KiB. No resource acceptance threshold was preregistered for this exploratory probe, so it has no PASS/FAIL decision.
- **C:** The regular index pattern may not reproduce the relation-degree distribution or scatter contention of actual generated graphs; batch timing excludes serving I/O and the marker path.
- **U:** No R107 data or quality outcome exists. Training compute and full-route budget remain unmeasured.

## Artifacts

- Raw JSON: `report.json`
- Runner: `scripts/preflight_r107_tensor_ops_attempt001.py`
- SHA-256 manifest: `SHA256SUMS`
