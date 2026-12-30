# R107 shape-only training-step preflight — attempt 003

Status: **EXPLORATORY / NOT PREREGISTERED; no R107 training or data.** The script exercised the proposed eight-layer GNN forward, BCE backward, and AdamW update on deterministic shape-only tensors. It created no graph records, semantic labels, task examples, checkpoint, or predictions. This is a training-kernel resource probe only; H3 remains `NOT_RUN`.

## Reproduction

From repository root:

```bash
python scripts/preflight_r107_training_ops.py --output /tmp/r107_training_preflight_replay.json
```

The source and raw report hashes are in `SHA256SUMS`. Environment: Python 3.12.14; PyTorch 2.6.0+cpu; AMD EPYC 9V74 host with five CPUs visible to the container; one PyTorch intra/inter-op thread. Each density cell uses batch size 4, 80 nodes/graph, 12 relation channels, width 64, eight layers, all 1,056 query rows/graph, two warmups and seven measured repeats. Each step includes tensor construction, forward, BCE backward and AdamW update. Edges are deterministic legal directed labeled facts with no self-loops or duplicate `(batch,relation-channel,source,target)` arcs, plus explicit inverse channels. They are not R107 semantic graphs and do not reproduce realistic relation-degree distributions. Alternating 0/1 BCE targets are compute placeholders only.

## Measurements

| Shape | Primitive facts/graph | Median per batch | Median per graph | Max process RSS |
|---|---:|---:|---:|---:|
| Sparse | 160 | 38.205 ms | 9.551 ms | 322,416 KiB (~314.9 MiB) |
| Dense | 640 | 46.875 ms | 11.719 ms | 322,416 KiB (~314.9 MiB) |

The RSS value is process-wide across the run, not isolated per training cell. The seven samples and environment details are in `report.json`.

## Rough maximum-fit projection

At 500 fit graphs, batch size 4, 50 epochs, and three model seeds, the arithmetic schedule is 18,750 optimizer steps. Multiplying by the measured shape-only per-batch medians gives 716.35 seconds (11.94 minutes) for all-sparse-shaped batches, 878.91 seconds (14.65 minutes) for all-dense-shaped batches, or 797.63 seconds (13.29 minutes) at a hypothetical 50/50 mixture. This calculation assumes all 1,056 query rows are trained each step; the registered fit sampler retains only positives plus up to 256 all-zero rows, so real head work may be lower. The projection is not an observed training duration or validated upper bound: data parsing/loading, split duplicate detection, dev evaluation/checkpoint selection, checkpoint I/O, route scoring, process startup, realistic graph degree skew, and run-to-run variation are absent.

## H / T / D / C / U

- **H:** The proposed batch-four GNN forward/backward/optimizer tensor shapes can execute in the available CPU budget without an immediate memory or per-step runtime blocker.
- **T:** Measure sparse and dense shape-only steps at batch 4 and Q=1,056 with BCE backward and AdamW, two warmups and seven repeats; report process HWM.
- **D:** Observed medians 38.205/46.875 ms per batch and process HWM 322,416 KiB. No preregistered threshold exists, so this is descriptive only; no PASS/FAIL.
- **C:** Inputs use regular synthetic indices, arithmetic features and placeholder targets. Actual fit sampling, serialization, graph isomorphism, data-loader costs, validation and training-loop orchestration can change total runtime substantially.
- **U:** No quality, convergence, model adequacy, full training run, complete inference route, or H3 speed ratio was tested. Static projection suggests the kernel workload alone is not an obvious runtime blocker on this host, but R107's full authorized-resource budget is still unresolved. Keep R107 `NOT_PREREGISTERED` until exact-commit independent review and full budget gates clear.

## Earlier partial attempts

Training-shape attempt 001 and attempt 002 are retained at their original paths. Attempt 001 used a regular edge pattern that could contain self-loops/duplicate channel arcs; attempt 002 corrected the indices but preceded output-contract assertions and did not archive an exact source hash at invocation. Neither is pooled into attempt 003. Attempt 003 adds runtime assertions for no self-loops and duplicate relation-channel arcs.
