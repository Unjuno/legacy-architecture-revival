# Evidence register

| Run | Type | Finding | Interpretation |
|---|---|---|---|
| [HDC digits pilot](hdc_digits_pilot/) | Exploratory, 3 training seeds | Learned representations improve HDC; distilled MLP alone is better on this task | H1 supported in this implementation; H2 noninferiority unconfirmed and latency confounded; H3 not supported for this task |

The archive includes all 21 model/seed metric rows and 9,450 clean test predictions with labels and test indices. No individual predictions for the perturbed test sets were archived; their aggregate results cannot be independently recomputed from the archive. No peak RSS or energy measurement is available. New studies should use the protocol and retain negative findings. No confirmatory result has been registered.

| [Marker passing synthetic pilot](marker_passing_pilot/) | Exploratory synthetic traversal checks; latest audit 3 seeds / 720 queries / 5 methods | Includes balanced fixed-label reachability, stronger FIFO/LIFO/layer-set/indexed baselines, and a separate cost-accounting rerun; all saved methods match exact reference labels; results vary with scheduling and neighbor order | Does not reproduce FAUSTUS or test H1/H2/H3; Python timing and object-size estimates are uncontrolled/implementation-specific; no architecture advantage is inferred |

| [R1 graph-quality intervention](faustus_representation_pilot/) | Synthetic H1 screen V2 under independently committed protocol, 3 seeds / 300 paired queries | Complete oracle graph 100%; degraded graph 53.3%; paired difference 46.7 pp (bootstrap 95% CI 41.0–52.3 pp) | PASS for this synthetic oracle-vs-corruption intervention only; no learned extractor, real data, H2 or H3 |

| [R1 relation-task v2](faustus_representation_pilot/relation_task_v2_20261203/) | Preregistered synthetic H1 screen, 3 seeds / 810 paired base graphs | Oracle graph 100%; degraded graph 67.4%; paired gain 32.6 pp (stratified bootstrap 95% CI 32.0–33.1 pp) | PASS for controlled graph-corruption sensitivity on this source-aligned synthetic task only; learned representations, language extraction, real data, H2 and H3 remain untested |

| [R1 graph-search secondary audit](faustus_representation_pilot/bfs_baseline_v2_20261203/) | Exploratory reuse of the same 1,620 archived graph records | Pattern-pruned BFS and marker passing agree on all 1,620 endpoint sets; exhaustive bounded path enumeration agrees on 1,612 completed records and reaches its fixed cap on 8 | Exact candidate parity supports implementation substitutability for this narrow path query; operation counts are scope-mismatched and do not establish a speed advantage |

| [R1 shallow-tree baseline](faustus_representation_pilot/tree_baseline_v2_20261203/) | Exploratory three-fold, leave-one-seed-out secondary analysis on the same 1,620 graph records | Depth-3 tree accuracy 87.4%, marker 83.7%; marker-minus-tree −3.7 pp (stratified paired-bootstrap 95% CI −4.9 to −2.5 pp); all three held-out seeds favor tree | H3-synthetic FAIL for this target-detection task; no broader H3 or computational-efficiency conclusion |

Detailed post-hoc error breakdown and label/seed/path-shape interpretation: [R1 tree error audit](../research/R1_TREE_BASELINE_ERROR_AUDIT.md). It shows the tree gains on degraded positives and loses on N1 near-miss false positives; no extra tuning or new test was performed.

| [Graph error ablation](faustus_representation_pilot/) | Registered synthetic ablation, 3 seeds / 300 paired queries | Drop-only accuracy 59.0%; relabel-only 70.0%; spurious-only 99.7%; combined 54.3% | Suggests the fixed detector is most sensitive to missing/mis-typed required paths in this generator only |
| [Table 3 collision filter](faustus_representation_pilot/) | Registered synthetic component audit, 3 property-order seeds × 6 marker counts | Exact candidate agreement; at N=640, compatible pair checks 65,408 vs. 204,480 all pairs | PASS for this component test; output remains quadratic and does not establish end-to-end or H1/H2/H3 benefit |
| [Combined DFA audit](faustus_representation_pilot/) | Registered synthetic audit, 3 seeds × 8 graph configurations | Exact accepted/candidate agreement; combined DFA expands fewer/equal states in all 24 cases | Supports prefix-state sharing in this synthetic recognizer; no semantic task, generic search, or H3 comparison |
| [Fixed marker cutoff](faustus_representation_pilot/) | Registered synthetic sensitivity intervention, 24 graphs × 6 cutoffs | K=8 retains median 10.1% of candidates and 0% of planted known positives; K=16 retains 76.1% and 50% | Illustrates candidate-volume/known-witness recall tradeoff for a simplified all-class cutoff; no runtime savings or source-faithfulness claim |

The marker-passing raw archive can be rechecked with `python scripts/verify_marker_passing_archive.py`; it validates recorded checksums, denominators, matched method records, prediction correctness, and (for the two strongest search-audit runs) regenerated query sets plus independent gold labels. This audit corrected a prior query-count arithmetic error in the detailed marker-passing report; no raw metrics changed.

The R1 relation-task v2 archive can be rechecked with `python scripts/verify_relation_task_v2.py`; an independent Table-2 regex traversal regenerates target candidates from saved graph edges and matches all 1,620 predictions. The verifier also recomputes edge metrics for all 810 pairs, checks 81 seed/class/path-shape strata, validates oracle correctness and aggregates, and checks archive hashes.

The R1 graph-search secondary archive can be rechecked with `python scripts/verify_bfs_baseline_v2.py`; it recomputes bounded enumeration, regex-pruned BFS, and marker endpoints/work from the fixed raw input and validates all candidate sets, cap statuses, summaries and hashes.

The R1 tree-baseline archive can be rechecked with `python scripts/verify_tree_baseline_v2.py`; it verifies hashes and split coverage, recomputes all feature vectors, traverses the saved tree structures for all 1,620 out-of-fold records, and recomputes summary metrics/bootstrap intervals.

The registered marker search baseline audit (720 synthetic queries, five exact methods) found LIFO state merging and indexed layer-set DP to have similar median work/time on the most demanding displayed cell; index build and storage costs are recorded separately. This is not an H3 or real-data result.
