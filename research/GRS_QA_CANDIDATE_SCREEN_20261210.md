# GRS-QA candidate screen — 2026-12-10

Status: **PRIMARY-SOURCE / AUTHOR-README SCREEN ONLY; NO DATA ARCHIVE OR CORPUS ROWS ACCESSED; NOT AN H1/H2/H3 EXPERIMENT.** The author README contains an illustrative schema example; it was read as documentation and was not used as benchmark evidence. Overall objective remains ACTIVE / NOT COMPLETE.

## H / T / D / C / U

- **H:** GRS-QA may support a narrow structured-input diagnostic of graph-path execution, but the published task appears to combine graph guidance with natural-language question answering. It is not yet established that its graph annotations give a formal, independently executable query semantics suitable for fixed marker passing.
- **T:** Review the peer-reviewed paper and author-controlled README at a pinned repository commit; check stated source datasets, graph construction, reported split counts, rights statements, and whether the documented task interface permits the same classical executor to produce answers without additional semantic inference. Do not retrieve the external archive or sample/corpus files.
- **D:** `DO_NOT_ADVANCE_TO_PAYLOAD_OR_EXPERIMENT`. Reconsider only after (1) exact external release identity and file hashes are bound, (2) a source-by-source rights and attribution review covers the derived corpus, (3) graph nodes/edges/query/answer are shown to admit a formal independent execution oracle, and (4) a fresh split has verified source-group separation and duplicate/leakage controls. If no independent executor semantics can be established from the supplied schema, reject it as a marker-passing accuracy benchmark; it may remain a graph-structure robustness study.
- **C:** An apparent marker-passing success on supplied gold graphs would test a tiny graph algorithm, not raw-language acquisition or FAUSTUS semantic inference. If graph annotations or question structure encode the gold route, the benchmark risks answer leakage. A graph-only representation may omit the semantic operation needed to resolve a question. Underlying datasets have distinct licenses and source conditions; a blanket CC BY 4.0 statement for the compilation cannot be assumed to erase them.
- **U:** No exact Drive release/version/hash, no archive/schema validation, no row counts independently reproduced, no source-group or duplicate audit, no formal alignment between query semantics and graph paths, and no current implementation/baseline comparison. All published counts and claims below are attributed to the paper, not verified against files.

## Source findings

Yone et al. (2026), “Reasoning Graph-Structured Question Answering: Datasets and Insights from LLM Benchmarking,” *Proceedings of LREC 2026*, pp. 5301–5316, DOI [`10.63317/4zjpmtqxxtx4`](https://doi.org/10.63317/4zjpmtqxxtx4), [ACL Anthology record](https://aclanthology.org/2026.lrec-1.414/). The paper constructs graphs from QA pairs and structured support/evidence fields in source datasets. It reports 1,996 MuSiQue, 16,301 2WikiMultiHopQA, 9,045 HotpotQA, and 2,796 GSM8K graph instances for the evaluated subset(s). The paper says the graph is guidance from context/evidence, and evaluates answer generation with Exact Match, token F1, and an LLM-as-judge. Its published limitation notes a highly imbalanced graph-type distribution; many structures are two-node bridge/comparison forms, while complex structures are sparse.

The official author repository is [`kyone138/grs-qa`](https://github.com/kyone138/grs-qa), `main` observed at commit `a7dee05c1792b552355354fc310c273256bcdc3b` (`git ls-remote`, 2026-12-10). The pinned [`README.md`](https://github.com/kyone138/grs-qa/blob/a7dee05c1792b552355354fc310c273256bcdc3b/README.md) has Git blob `7bdc521066892fe1878f6fbdfa908fdb6990802b`; it states that the dataset is CC BY 4.0 and points to an external Google Drive folder because of file-size limits. The repository has no root `LICENSE` at this commit (GitHub contents API returned 404); the README statement is the observed dataset-level grant. No Drive request was made.

The README names HotpotQA, MuSiQue, 2WikiMultiHopQA, and GSM8K. The peer-reviewed paper additionally describes **DARG-processed GSM8K** and its appendix lists upstream terms: 2WikiMultiHopQA Apache-2.0, HotpotQA CC BY-SA 4.0, MuSiQue CC BY 4.0, GSM8K MIT, and DARG ODC-By. This source-list difference and the mixed upstream terms require lineage/attribution review before reuse or redistribution; this screen makes no legal conclusion. The paper's compilation license alone is not treated as a substitute for source-specific obligations.

The author README describes directed graphs of evidence sentences/equations and positive plus structurally perturbed negative graphs (edge/node perturbations; width/depth perturbations for GSM8K). These are useful annotations for studying whether models react to graph structure. They do not, on the source evidence reviewed, define a truth-functional query over graph nodes that a marker-passing executor can answer unaided. The reported downstream task remains natural-language QA, which requires interpreting the question and evidence, not merely finding a path.

## Fit against Legacy Architecture Revival

| Research question | Current fit |
|---|---|
| H1, fixed classical executor / improved representation | Unresolved: a query-to-node or query-to-answer formal contract has not been established. Gold graphs alone do not isolate representation construction. |
| H2, transferred representation / lightweight execution | Possible only if graph construction/extraction is part of the online path and all model, preprocessing, and decoding costs are charged. The paper's gold-graph prompt condition cannot stand in for this route. |
| H3, classical vs lightweight neural | A graph-only traversal microbenchmark would be narrow and likely dominated by simpler BFS/DFS baselines; it would not show semantic reasoning advantage. An NL QA comparison would require an adequate, comparable language-to-graph front end. |
| Historical FAUSTUS claim | None. The task is a contemporary multi-hop QA/graph-prompt benchmark and does not evaluate a historical marker-passing system. |

## Decision and next step

**`PARK_AS_NONPRIMARY_CANDIDATE_PENDING_INTERFACE_AND_LINEAGE_AUDIT`.** GRS-QA should not displace the unresolved FAUSTUS/Natural Logic path or trigger payload access. Its promising feature is paired textual contexts and explicit reasoning graphs; its present mismatch is that graph edges are guidance annotations while the target is natural-language QA. The immediate useful step is a data-free interface specification: state the required query object, graph semantics, output derivation, and independent oracle; reject the candidate if these cannot be grounded in the primary source. Separately reconcile the author README's source list with the paper and establish exact data lineage/rights before any archive access.

### References

1. Yone et al. (2026), LREC 2026, DOI `10.63317/4zjpmtqxxtx4`, pp. 5301–5316.
2. Author-controlled README at commit `a7dee05c1792b552355354fc310c273256bcdc3b`, Git blob `7bdc521066892fe1878f6fbdfa908fdb6990802b`.
3. Fahlman, Lin & Wang (2006), “Marker-Passing Inference in the Scone Knowledge-Base System,” KSEM 2006, pp. 114–126. The source describes marker passing as useful for common KB operations but not logically complete by itself; variable-binding searches may require serial case-by-case bookkeeping. This is source context, not a performance attribution for GRS-QA.

No candidate data, sample files, or model were fetched or opened. No dataset was used, no external compute/API inference was requested, and no experiment or hypothesis decision was made.
