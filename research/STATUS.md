# Current research status

Last reviewed: 2026-12-03. This is the live status summary; dated plans and result archives preserve the state and claims applicable to their own runs. The current evidence register is [results/README.md](../results/README.md).

## R1: marker passing and relation reasoning

The project has a primary-source-audited partial implementation of Norvig's Figure 8 path recognizer and Table 3 candidate proposer, with fixture-checked agenda and storage components. It is not a complete FAUSTUS/KODIAK implementation: parser integration, semantic knowledge representation, full agenda acceptance policy, and text-understanding evaluation are missing.

| Evidence | Status and boundary |
|---|---|
| Synthetic graph-quality intervention, relation-task v2 | **PASS**, narrowly: on 810 paired project-generated graphs, the fixed recognizer/proposer scored 100.0% on oracle graphs and 67.4% on degraded graphs; paired gain +32.6 percentage points (95% CI 32.0–33.1). This measures sensitivity to graph corruption, not learned representation improvement. |
| H1 with learned/extracted representations | **NOT_RUN**. No modern extractor was trained or evaluated. The graph-quality PASS does not establish H1. |
| Search comparison | Pattern-pruned BFS and marker passing had endpoint parity on 1,620 archived graph records. Exhaustive bounded walks matched on 1,612 completed records; 8 hit the registered cap, so dataset-wide parity is **UNCERTAIN**. Operation counts have different scopes; no timing or resource advantage was measured. |
| H3 synthetic tree comparison | **FAIL** for this narrow target-detection task: marker passing 83.7%, depth-3 tree 87.4%; marker-minus-tree −3.7 pp (95% CI −4.9 to −2.5). This is exploratory secondary analysis on already-viewed synthetic data. It does not settle broad H3. |
| H2, real-data confirmation, broad H3 | **NOT_RUN**. No complete graph-to-answer path or matched end-to-end resource benchmark has been evaluated. |
| Historical causation | **UNESTABLISHED**. Primary-source review documents specific FAUSTUS limits and design tradeoffs; modern synthetic results cannot prove why historical systems underperformed. |

The tree analysis partly recovers degraded positives using the inherited base-graph label, while also producing near-miss false positives. Those answers can lack a supporting path in the observed corrupted graph. Keep latent relation recovery distinct from proof support in the observed graph in any new study. The folds share all generated path shapes, so this analysis does not test path-shape generalization.

## Next work and resume procedure

1. The preregistered [HotpotQA evidence-retrieval pilot](R1_HOTPOTQA_EVIDENCE_RETRIEVAL_PLAN.md) is now archived. It is a public-split exploratory comparison on 5,899 bridge questions, not blind confirmation. Marker propagation improved exact two-title accuracy over BM25 by 4.36 pp (95% paired bootstrap CI +2.66 to +6.05), but was about 2.79× slower at median latency and had lower title F1. Its narrow outcome is **UNCERTAIN**, not an efficiency gain; see [result archive](../results/hotpotqa_evidence_pilot_20261203/README.md) and [post-run audit](R1_HOTPOTQA_POST_RUN_AUDIT.md).
2. Do not expand this public-split result into a full QA, relation-extraction, or broad H3 claim. The 34.2% exact title-seed miss rate and lower F1 suggest that entity/title linking and candidate recall are key limits. Any learned linker follow-up needs a separately frozen protocol, a licensed offline extractor, explicit preprocessing cost, and an untouched evaluation set or new grouped split.
3. H1 and H2 remain **NOT_RUN**. Before a learned graph extraction study, identify a licensed offline extractor that fits the available CPU/memory budget and freeze its version, source, and costs. If confirmatory testing is needed, predeclare a held-out split or use the official hidden-label test route. Report answer accuracy, supporting evidence, graph quality, and full-path costs separately. Include A–G groups when feasible and O as diagnostic only; do not infer speed from unlike operation units.
4. Keep prior synthetic and public-split results as pilot evidence. Do not retune viewed data and call it confirmation. Freeze seeds, splits, metrics, thresholds, and archive paths before opening new evaluation data.

Corpus-backed antipromiscuity is **PARKED / NOT_RUN** until a rights-cleared representative text sample, an operational definition of marker counts, an inference-class policy supported by the source, and an externally justified `m` protocol are fixed. The source-explicit eligibility gate and deterministic top-`m` selector have passed mechanics fixtures only; they do not provide corpus or performance evidence.

## Archive interpretation

- [HotpotQA evidence-retrieval plan](R1_HOTPOTQA_EVIDENCE_RETRIEVAL_PLAN.md) is a frozen preregistration snapshot; its NOT_RUN banner describes status at registration. Execution is archived separately in [run_02](../results/hotpotqa_evidence_pilot_20261203/README.md). Initial run_01 is retained with its documented latency-bootstrap-seed deviation; run_02 is the canonical rerun and independent reproduction passes.
- [Synthetic relation-task plan](R1_SYNTHETIC_RELATION_TASK_PLAN.md) is the frozen v2 protocol, executed and archived. Its status banner was clarified after execution; the protocol was frozen in commit `82dd595361cb70c3a10cabc1108f0f8d71308720`. The v1 draft was superseded before evaluation.
- [Marker-passing learned-knowledge plan](R1_MARKER_PASSING_PLAN.md) remains unrun for its real-data/learned-extraction confirmation scope. Synthetic mechanics and graph-quality screens are separate studies, not completion of that plan.
- The older [synthetic graph-quality archive](../results/faustus_representation_pilot/README.md) records earlier runs. Its protocol-timing uncertainty applies to those runs, not the separately frozen relation-task v2 study.
- [Results register](../results/README.md), per-run manifests, raw outputs, and checksums retain the detailed reproduction records.
