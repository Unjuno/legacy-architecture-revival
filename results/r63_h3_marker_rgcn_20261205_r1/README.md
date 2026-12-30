# R63 H3 confirmation: typed marker passing vs small R-GCN

**Status: H3 PASS (narrow, synthetic pre-structured task); independent replay PASS.** This does not establish natural-language extraction, broad semantic reasoning, H1/H2, a general architecture advantage, or a historical failure cause.

## Frozen question and protocol

The preregistered question was whether exact two-step typed marker passing could match an adequate small relation-aware GNN while providing at least 2x complete-path speed on fresh structured R63 graphs. The frozen protocol is [R63_H3_MARKER_RGCN_CONFIRMATION_PLAN.md](../../research/R63_H3_MARKER_RGCN_CONFIRMATION_PLAN.md), committed before confirmation generation and final scoring. The confirmation corpus is seed 6312, 4,800 clusters / 9,600 TRUE-or-UNKNOWN queries, with fresh entities and template lineages 12–15. Its independent structure/rendering/closure audit passed with 0 errors; train and H1-dev entity overlaps are both zero.

The comparator gate used only R63-v5 train data and a locked 20% heldout split. All three R-GCN seeds scored 100%, above the registered 95% mean / 90% per-seed gate. Only after this gate passed did the runner open the fresh confirmation file. M is deterministic typed two-hop marker passing with zero learned weights. N is a two-layer width-16 relation-aware GNN with 32-unit readout, trained for 100 epochs; seeds 11/23/37. Neither path uses attention.

## Results

| Measure | Result |
|---|---:|
| Adequacy gate | 100% for each of 3 seeds |
| Marker accuracy | 100% (9,600/9,600) |
| R-GCN accuracy | 100% for each seed (9,600/9,600) |
| Paired cluster accuracy difference M−N | 0.00 pp; 95% CI [0.00, 0.00] |
| Complete-path speed ratio N/M | 15.029x; paired-cluster bootstrap 95% CI [14.911, 15.150] |
| Median per-cluster latency, marker | approximately 0.0168 ms |
| Median per-cluster latency, R-GCN | approximately 0.237 ms across seeds/passes |
| Learned runtime weights | marker 0 bytes; R-GCN 41,103 bytes total across 3 seeds (13,701 each) |
| Peak worker RSS | both 636,924 KiB (tie; no memory advantage established) |
| Offline fitting | 68.6 s for the 3 gate seeds; 88.8 s for final 3 seeds |
| Energy | NOT_MEASURED |

Timing covers JSON row parsing, node indexing and graph/tensor feature construction, execution, and answer output for the first 200 confirmation clusters; seven randomized passes; one CPU thread; fresh subprocesses. R-GCN model loading is measured separately (about 1.6–2.3 ms/pass). Host CPU model and clock governor were unavailable. The same reported peak RSS for all isolated workers suggests a large common process baseline; treat RSS as tied under this measurement, not as evidence of equality in intrinsic memory requirements. No energy result is claimed.

Decision follows the registered criterion: exact marker accuracy, lower paired accuracy bound above −1 pp, lower paired-cluster speed-ratio bound above 2x, and marker RSS / learned weight bytes no greater than the neural route. All criteria passed. This result is an H3 finding only; it does not establish H1 (representation improvements) or H2 (transfer), and cannot prove why historical systems fell short.

## Independent audit and artifacts

- Confirmation structural audit: `verification.json` (PASS, 0 errors; 4,800 rows, balanced labels/cells, exact rendering and closure, zero entity overlap).
- Run 001: preserved implementation error before confirmation access; no metrics. See `run_001/attempt.json`.
- Run 002: authoritative scoring run; raw predictions, raw 28 worker timing records, six gate/final model state dictionaries, metrics, environment metadata, and independent replay are stored under `run_002/`.
- Independent replay: `run_002/independent_verification.json` PASS, zero errors; replayed 4,800 rows and 28 timing records; independently recalculated all predictions, gate accuracies, confidence intervals, and speed statistic.
- Runner: `../../experiments/r63_text_to_graph/run_h3_marker_rgcn_v2.py`; auditor: `../../scripts/verify_r63_h3_rgcn_outcome_replay_v2.py`.

Reproduce from repository root with Python 3.12, NumPy 2.3.5 and CPU PyTorch 2.7.1:

```bash
python experiments/r63_text_to_graph/run_h3_marker_rgcn_v2.py \
  --train results/r63_train_feasibility_20261205_r5/train.jsonl \
  --confirmation results/r63_h3_marker_rgcn_20261205_r1/confirmation.jsonl \
  --output-dir results/r63_h3_marker_rgcn_20261205_r1/reproduction_run
python scripts/verify_r63_h3_rgcn_confirmation_v2.py \
  --train results/r63_train_feasibility_20261205_r5/train.jsonl \
  --confirmation results/r63_h3_marker_rgcn_20261205_r1/confirmation.jsonl \
  --run results/r63_h3_marker_rgcn_20261205_r1/reproduction_run \
  --report results/r63_h3_marker_rgcn_20261205_r1/reproduction_run/independent_verification.json
```

Raw data and all run artifacts are checksummed in `SHA256SUMS`. This synthetic graph benchmark is intentionally narrow: it tests the execution mechanism once predicates, graph, rule, and query are already structured. It is not an end-to-end NLP win.
