# R69 development evaluation

## Gate decision

**All 12 registered program × query-count cells PASS the development adequacy gate.** Across three frozen R68 MLP seeds, both the unchanged marker executor and frozen MLP scored 100% in every cell. Each cell has 300 audited clusters, exact registered query balance, and an independently replayed prediction set. The independent replay also recomputed all per-cluster accuracies and the deterministic 10,000-draw accuracy/latency bootstrap summaries; all reports PASS.

| Queries per graph | Marker/MLP point-speed range across 9 cells | Accuracy in every seed/route | Gate |
|---:|---:|---:|---|
| 8 | 1.131–1.233× | 100% | PASS |
| 32 | 1.442–2.251× | 100% | PASS |
| 128 | 3.492–3.926× | 100% | PASS |
| 256 | 4.569–4.959× | 100% | PASS |

The speed values are exploratory development measurements, not confirmation evidence or a gate. In particular, R69's frozen speed criterion is adjudicated only on fresh confirmation data. The development results do not change the registered Q levels or thresholds.

## Measurement context and limits

The environment is Python 3.12.14, NumPy 2.3.5, PyTorch 2.6.0+cpu, FP32, batch size one, one Torch thread, CPU only, on AMD EPYC 9V74 with five visible CPUs. CPU frequency/governor were unavailable; no energy meter was used. The timed path includes JSON parsing and per-request representation/query processing for each route. Only three already-known synthetic programs, one nonrecursive inference step, fixed 62-node graphs, and the R68 models/tables are in scope. No language extraction, new-program transfer, or broad architecture claim follows.

All metrics, raw route predictions, bootstrap summaries, gates, replay records, host metadata, and failed attempts are listed in `DEVELOPMENT_EVALUATION_SHA256SUMS.txt`. Initial setup, scoring-loader, source-syntax, and replay-order failures are retained under `attempt_002` through `attempt_005` or in their corresponding run directory. No R69 confirmation data have been generated or scored yet.
