# R8 WebNLG+ semantic-parsing candidate audit

Reviewed: 2026-12-04. Status: **CONDITIONAL H1/H2 CANDIDATE; no dataset payload accessed; no experiment run**.

## Primary sources and task fit

1. Gardent, Shimorina, Narayan, and Perez-Beltrachini (ACL 2017), “Creating Training Corpora for NLG Micro-Planners,” DOI [10.18653/v1/P17-1017](https://doi.org/10.18653/v1/P17-1017), [ACL Anthology](https://aclanthology.org/P17-1017/). The abstract describes semi-automatic pairing of DBpedia RDF data with crowdsourced texts, varying graph size/shape and text realization. It establishes the corpus's data-to-text construction, not an extraction result.
2. Castro Ferreira et al. (WebNLG+ 2020), “The 2020 Bilingual, Bi-Directional WebNLG+ Shared Task: Overview and Evaluation Results,” [ACL Anthology](https://aclanthology.org/2020.webnlg-1.7/). Its abstract explicitly defines both RDF-to-text generation and text-to-RDF semantic parsing and says the extended data supports training/evaluation of semantic parsers. This primary source supports semantic parsing as an intended task direction. It does not establish that any WebNLG-trained parser generalizes beyond this corpus.

Official data repository: [`shimorina/webnlg-dataset`](https://gitlab.com/shimorina/webnlg-dataset), inspected at immutable commit [`587fa698bec705efbefe72a235a6019c2b9b8b6c`](https://gitlab.com/shimorina/webnlg-dataset/-/tree/587fa698bec705efbefe72a235a6019c2b9b8b6c). The root README says release v3.0 is the WebNLG+ 2020 bilingual/bidirectional release; `release_v3.0/README.md` says the English material is based on v2.1 and publishes train/dev entry and lexicalization counts. The English tree has `train`, `dev`, and `test` directories. Only repository metadata, the two README files, the root license statement, and directory names were read; no examples, split labels, or test contents were opened or downloaded.

## Rights and provenance

At the pinned upstream commit, the root README declares **CC BY-NC-SA 4.0**; the release v3.0 README repeats that the WebNLG data is under CC Attribution-Noncommercial-Share Alike 4.0 International. The bytes of those two README files were fetched only to verify provenance and hashed:

| Upstream file | SHA-256 |
|---|---|
| `README.md` | `44524553b2aa0d69617709a790ed89d315e70bef7916744e1eb87a4c01104c47` |
| `release_v3.0/README.md` | `7719a396610b2f54efc12ed2b2b5ca868d381ef4733aedeb54038872690fbba` |

The secondary GEM data card currently labels its dataset CC BY-NC 4.0, which omits the share-alike condition stated by the upstream publisher. Follow the stricter, version-pinned upstream CC BY-NC-SA 4.0 notice; do not rely on the looser mirror metadata. Any later data archive or adapted per-example outputs must carry attribution, identify modifications, preserve the applicable noncommercial/share-alike terms, and be reviewed before publication. This is a noncommercial research candidate, not an unrestricted commercial-deployment dataset. No WebNLG text, RDF record, or prediction is in this audit.

## Scientific fit and limits

| Question | Assessment |
|---|---|
| H1 representation intervention | Promising: compare representations extracted from English lexicalizations while holding a graph-query executor fixed. The 2020 task explicitly includes semantic parsing. |
| H2 transfer to a lightweight runtime | Plausible: use an offline parser to compile text to a compact typed graph, then query the graph with a fixed marker executor. The parser's ingestion time, memory and bytes must be reported separately and in any workload-level amortization. An online call to a large parser cannot be described as a fully lightweight path. |
| H3 classical advantage | A secondary graph-query study could compare marker propagation with BFS and a small neural graph/query model over the same extracted/oracle graph. It would be a WebNLG-derived query task, not a WebNLG leaderboard result. |
| Faithfulness to history | Limited: the generic relation-path marker runtime is not a source-faithful complete FAUSTUS/KODIAK system. A positive result would not explain historical failure. |
| Representation ambiguity | Material: multiple lexicalizations may verbalize one triple set; aggregation, referring expressions, omissions, crowdworker errors and rephrasings complicate exact inverse mapping. The data card describes semantic parsing, but that does not guarantee every reference uniquely expresses every triple. Establish annotation validity on development data and retain all invalid/ambiguous cases under a frozen policy. |
| Generalization | Limited: WebNLG is domain/category structured, draws RDF data from DBpedia, and its text was collected for data-to-text. Pretraining overlap and benchmark familiarity remain possible. Entity/property and graph-shape overlap must be reported. |

## Decision and next action

Advance WebNLG+ v3.0 English to a **validation-only feasibility protocol**, subject to the explicit CC BY-NC-SA 4.0 terms. Before reading train/dev examples, preregister the exact artifact/revision, record-level grouping and split, a deterministic A parser, the modern representation learner, the fixed classical executor, ontology/entity candidate handling, adequacy thresholds, and full-path cost boundary. Use training data only for fitting and development data only for the preregistered adequacy decision; do not access official test labels in this feasibility stage. If multi-triple reference fidelity or parser adequacy is insufficient, preserve the failure and reject this candidate without opening test data.

This is candidate triage, not an H1/H2/H3 result. The overall project goal remains active.


## Post-audit access/update (2026-12-04)

Train/dev source XML was later accessed under the registered R8 feasibility work; official test files were not accessed. Attempts r1/r2 revealed incomplete source selection (size-1 files only), and r2 is invalidated. Pinned GitLab metadata—not dataset outcomes—shows each split has 16 XML files for sizes 1–5 and 4 for sizes 6–7. The corrected inventory checks are documented in the [R8 protocol amendment](R8_WEBNLG_SEMANTIC_PARSING_PLAN.md#source-inventory-correction-and-invalid-run-record-2026-12-04). The original audit statements above record the state at initial review.
