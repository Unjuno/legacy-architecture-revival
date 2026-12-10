# R85 graph-equivariant comparator adequacy — 2026-12-07 r1

## Decision

**COMPARATOR_ADEQUACY_PASS; independent data and prediction audits PASS. H3 confirmation NOT_RUN.** Three frozen eight-round directed GNN seeds exceed the registered 95% overall and 90% per-stratum development gates. This is an adequacy result for this project-generated graph reachability task only. It is not an H1/H2/H3 result, a speed or memory advantage, or an explanation of R84's failed MLP screen.

## Protocol and data

The clean preregistration/code-lock commit is `65d63c1a113aa12d49ea7389340ed858b041d589`. The frozen source set has SHA-256 `1b4042e6ab581858c3f8242ade69eab19b94958d252bb16638ccd91b1181c823`. Python 3.12.14, PyTorch 2.6.0+cpu, NumPy 2.3.5 and NetworkX 3.7 ran on the recorded CPU-only environment. The task uses 16-node directed graphs and reachability queries with positive shortest depths 1–4 and unreachable negatives.

The CC0 archive contains 1,000 fit theories / 32,000 queries and 1,000 development theories / 32,000 queries, each split grouped into five fixed clusters. Fit hash: `aaac8fa19ef005ccab17837768f28bf2ebbcf3929b7630744eb04706a1da493c`. Dev hash: `61fba2319c26fa0925e7c4bd470c0f68b1350527ebfc34483051614d6960339d`.

The independent data audit returns `PASS_DATA_AUDIT`: every label and shortest depth matches a separate stdlib BFS; an independently coded fixed-point bitset marker agrees on every query; the generation and archive checksums pass; and no graph isomorphic to another R85 graph or any of 2,000 R84 fit/dev topologies was found. R84 was only a topology-disjointness reference; its labels and predictions did not enter training or scoring. Full evidence is in [`audits/data_audit.json`](audits/data_audit.json).

## Frozen training and dev results

The GNN has 87,169 parameters (348,676 float32 parameter bytes), uses 8 rounds and width 64, and ran 100 epochs / 6,300 optimizer updates for each of seeds 8517, 8529 and 8543. Fit times were 546.634 s, 554.911 s and 561.689 s; training-process peak RSS was 455,296 KiB. Final-epoch checkpoints only were used; no development-based tuning or selection occurred.

| Seed | Correct / 32,000 | Accuracy | Theory-cluster bootstrap 95% CI | Gate |
|---:|---:|---:|---:|---|
| 8517 | 31,998 | 99.9938% | 99.9844%–100.0000% | PASS |
| 8529 | 31,990 | 99.9688% | 99.9063%–100.0000% | PASS |
| 8543 | 31,993 | 99.9781% | 99.9406%–100.0000% | PASS |
| Seed macro mean | — | 99.9802% | 99.9469%–99.9990% | PASS |

Every seed exceeds 90% in each stratum. All three score 100% on depths 2, 3 and 4. Seed 8517 scores 99.95% at depth 1 and 100% on negatives; seed 8529 scores 100% at depth 1 and 99.9375% on negatives; seed 8543 scores 99.95% at depth 1 and 99.9688% on negatives. Exact counts are preserved in [`dev_report.json`](dev_predictions/dev_report.json) and the independent audit.

The independent NumPy replay of all 96,000 predictions has zero label or prediction mismatches. The independent theory-cluster bootstrap uses 10,000 replicates and seed 85001. Status: `COMPARATOR_ADEQUACY_PASS`.

## Cost and scope

Training used one CPU thread and consumed 1,663.2 seconds summed across the three seeds (about 27.7 minutes); its process peak RSS was 455,296 KiB. The one-shot dev scorer took 25.52 seconds across all seeds, with 268,172 KiB process peak RSS. These are execution records for reproducibility, **not a matched efficiency comparison**. No marker-vs-GNN speed, throughput, end-to-end deployment memory advantage, hardware-neutral claim, energy result, or H3 gate was measured.

This screen also does not identify the cause of the earlier R84 MLP failure. The data are synthetic and share a restricted task family with fresh graph instances; the candidate is one graph-equivariant neural comparator, not the legacy mechanism itself. H1 representation lift, H2 transfer, natural-language feature extraction, broad out-of-distribution performance, and historical causation remain unresolved.

## Reproduction

From the repository root and the frozen commit, follow commands in [`experiments/r85_gnn_adequacy/README.md`](../../experiments/r85_gnn_adequacy/README.md). They cover fit/dev generation, independent data audit, fit-only training, one-shot dev scoring, and independent NumPy/BFS verification. The original generator manifest/checksums remain in this archive; `models/SHA256SUMS` and `dev_predictions/SHA256SUMS` cover their respective result sets. A complete recursive result manifest is [`ARCHIVE_SHA256SUMS`](ARCHIVE_SHA256SUMS).

## Next action

Keep the R85 dev split closed. The next candidate experiment must be separately preregistered on fresh confirmation data. A reasonable next cycle is an H3 marker-versus-frozen-GNN test at proof depths 5–8 with full-path, matched-CPU timing and cluster-level quality/speed uncertainty; it must not reuse this dev split for tuning. Do not describe R85 as project completion.
