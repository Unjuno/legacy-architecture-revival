# Current research status

Last reviewed: 2026-12-04. This is the live status summary; dated plans and result archives preserve the state and claims applicable to their own runs. The current evidence register is [results/README.md](../results/README.md).

## R0: HDC/VSA for classification

The previously inspected sklearn digits pilot has now been reproduced exactly from the committed runner on the original fixed split. Under Python 3.12.14, PyTorch 2.10.0+cpu, NumPy 2.3.5, and scikit-learn 1.8.0, every A–G clean prediction (9,450 total), test label/index, aggregate noisy/shifted metric, teacher agreement, and model byte count matched the historical archive from Python 3.13.5. The reproduced MLP baselines remain faster/smaller and generally as accurate or better than the HDC variants on this task. Timing medians changed and are environment-specific; no HDC efficiency claim follows. See the [reproduction archive](../results/hdc_digits_reproduction_20261204/README.md), [pre-run protocol](R0_HDC_REPRODUCTION_PLAN_20261204.md), and [independent verifier](../scripts/verify_hdc_reproduction.py).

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

1. The HotpotQA public-split pilot and exact HDC reproduction are archived. The former is **UNCERTAIN** on a narrow retrieval task (+4.36 pp exact pair accuracy, but marker 2.79× slower with lower title F1); the latter reproduces all historical HDC digits predictions but still favors the MLP baselines on this fixed task. Neither is confirmation or general architecture evidence.
2. Continue R1 with an H1-focused source/data audit before training. The [CodRED audit](R1_CODRED_DATASET_AUDIT.md) finds it conditionally useful for generic cross-document relation extraction but not source-faithful FAUSTUS: Wikidata relation predicates are not Norvig's KODIAK primitive links, the released evidence package and file-level terms need further review, and full-wiki retrieval exceeds the present CPU/storage scope. Do not use it as a FAUSTUS test by relabeling its predicates. CLUTRR has separate relation-algebra and rights/provenance problems; HotpotQA labels documents, not semantic triples, and its validation split has been viewed.
3. Since no source-faithful real dataset/extractor pair is established yet, proceed with a **project-authored, KODIAK-aligned surface-to-graph H1 screen**, labeled synthetic and strictly separated from claims about real language understanding. Freeze disjoint training/evaluation paraphrase families, path compositions, and entity IDs; compare a fixed marker engine on manually/specification-derived graphs versus graphs from a learned extractor, with an independent Table-2/Table-3 oracle and all extraction/graph/inference costs recorded. Search in parallel for a license-cleared real corpus and an independently justified adapter. If the synthetic surface templates do not carry meaningful held-out generalization, do not interpret an H1 screen as evidence about modern language representations.
4. Only after the task output supports the target answer, preregister an H2 full-path comparison and an H3 comparison against a tuned small non-attention baseline. Keep previous synthetic/public-split results as pilot evidence; do not retune viewed data and call it confirmation. Freeze seeds, splits, metrics, thresholds, and archive paths before opening evaluation data.

Corpus-backed antipromiscuity is **PARKED / NOT_RUN** until a rights-cleared representative text sample, an operational definition of marker counts, an inference-class policy supported by the source, and an externally justified `m` protocol are fixed. The source-explicit eligibility gate and deterministic top-`m` selector have passed mechanics fixtures only; they do not provide corpus or performance evidence.

## Archive interpretation

- [HotpotQA evidence-retrieval plan](R1_HOTPOTQA_EVIDENCE_RETRIEVAL_PLAN.md) is a frozen preregistration snapshot; its NOT_RUN banner describes status at registration. Execution is archived separately in [run_02](../results/hotpotqa_evidence_pilot_20261203/README.md). Initial run_01 is retained with its documented latency-bootstrap-seed deviation; run_02 is the canonical rerun and independent reproduction passes.
- [Synthetic relation-task plan](R1_SYNTHETIC_RELATION_TASK_PLAN.md) is the frozen v2 protocol, executed and archived. Its status banner was clarified after execution; the protocol was frozen in commit `82dd595361cb70c3a10cabc1108f0f8d71308720`. The v1 draft was superseded before evaluation.
- [Marker-passing learned-knowledge plan](R1_MARKER_PASSING_PLAN.md) remains unrun for its real-data/learned-extraction confirmation scope. Synthetic mechanics and graph-quality screens are separate studies, not completion of that plan.
- The older [synthetic graph-quality archive](../results/faustus_representation_pilot/README.md) records earlier runs. Its protocol-timing uncertainty applies to those runs, not the separately frozen relation-task v2 study.
- [Results register](../results/README.md), per-run manifests, raw outputs, and checksums retain the detailed reproduction records.
