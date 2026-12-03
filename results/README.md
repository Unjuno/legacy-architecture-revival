# Evidence register

| Run | Type | Finding | Interpretation |
|---|---|---|---|
| [HDC digits pilot](hdc_digits_pilot/) | Exploratory, 3 training seeds | Learned representations improve HDC; distilled MLP alone is better on this task | H1 supported in this implementation; H2 noninferiority unconfirmed and latency confounded; H3 not supported for this task |

The archive includes all 21 model/seed metric rows and 9,450 clean test predictions with labels and test indices. No individual predictions for the perturbed test sets were archived; their aggregate results cannot be independently recomputed from the archive. No peak RSS or energy measurement is available. New studies should use the protocol and retain negative findings. No confirmatory result has been registered.

| [Marker passing synthetic pilot](marker_passing_pilot/) | Exploratory synthetic traversal check, 3 seeds / 300 queries | Initial toy had query-specific labels and only positives; follow-up shared-relation task achieved 100% on 240 synthetic positives/negatives; scaling diagnostic agreed with exact recursion on 720 queries, but balanced follow-up has 1,440 stratified synthetic queries with 100% oracle agreement, and a matched traversal comparison includes exhaustive DFS and FIFO BFS; results depend strongly on scheduling and neighbor order; no modern model comparison | Does not reproduce FAUSTUS or test H1/H2/H3; timing is uncontrolled and no architecture advantage is inferred |

| [R1 graph-quality intervention](faustus_representation_pilot/) | Synthetic H1 screen V2 under independently committed protocol, 3 seeds / 300 paired queries | Complete oracle graph 100%; degraded graph 53.3%; paired difference 46.7 pp (bootstrap 95% CI 41.0–52.3 pp) | PASS for this synthetic oracle-vs-corruption intervention only; no learned extractor, real data, H2 or H3 |

| [Graph error ablation](faustus_representation_pilot/) | Registered synthetic ablation, 3 seeds / 300 paired queries | Drop-only accuracy 59.0%; relabel-only 70.0%; spurious-only 99.7%; combined 54.3% | Suggests the fixed detector is most sensitive to missing/mis-typed required paths in this generator only |

The marker-passing raw archive can be rechecked with `python scripts/verify_marker_passing_archive.py`; it validates recorded checksums, denominators, matched method records, and prediction correctness. This audit corrected a prior query-count arithmetic error in the detailed marker-passing report; no raw metrics changed.

The registered marker search baseline audit (720 synthetic queries, five exact methods) found LIFO state merging and indexed layer-set DP to have similar median work/time on the most demanding displayed cell; index build and storage costs are recorded separately. This is not an H3 or real-data result.
