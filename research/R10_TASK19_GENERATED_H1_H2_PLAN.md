# R10: generated path-finding relation representation and compiled runtime

Status: **PREREGISTRATION; NOT_RUN.** No new generated corpus has been produced, no model has been fitted on R10 records, and no R10 evaluation outputs exist. Do not use bAbI Task 19 train/validation/test records or the closed bAbI Task 17 test in this study. This is project-generated synthetic evidence, not an official bAbI benchmark result.

## Motivation and source basis

The R9 Task 17 evaluation showed a positive learned relation-representation effect on a fixed paraphrase family but inadequate quality and failed compilation equivalence. The Task 19 source task adds multi-edge path composition, a distinct execution workload. However, all existing bAbI Task 19 train material has already been read and used in prior feasibility and model studies, so a new random split of those records would not be independent. R10 therefore generates new worlds and story IDs from deterministic fresh seeds, guided by the original path-finding task semantics.

Primary sources:

- Weston et al. (2015), *Towards AI-Complete Question Answering: A Set of Prerequisite Toy Tasks*, arXiv:1502.05698, https://arxiv.org/abs/1502.05698, §3.19, p. 5: Task 19 is path finding over direction-labeled locations and asks for the direction sequence connecting two locations; the paper says it effectively involves search.
- Facebook archived bAbI generator `PathFinding.lua`, commit [`ccd8fd6af76d35346109e7bb5f7de9138d055e01`](https://github.com/facebookarchive/bAbI-tasks/blob/ccd8fd6af76d35346109e7bb5f7de9138d055e01/lua/babi/tasks/PathFinding.lua): grid locations, path length, decoys, and prevention of alternate short source-target paths. This is BSD-licensed generator software. R10 is a new project implementation informed by task semantics and uses no released bAbI split records or copied example text. It is not a replication of the complete generator.

## Independent hypotheses

- **H1 (representation only):** Holding the graph-path executor fixed, a frozen contextual relation representation trained only on canonical direction sentences improves end-to-end exact path accuracy on held-out generated paraphrase templates over an exact-cue symbolic parser by at least 10 percentage points, with a positive story-cluster 95% CI and absolute accuracy ≥0.95.
- **H2 (compiled runtime):** Compiling the frozen B relation predictions for the preregistered finite cue inventory into a cue-to-direction table (C) keeps exact path accuracy within 1 percentage point of B and reduces complete-path median latency by at least 2×, with lower 95% story-bootstrap bound ≥2×, no larger serialized runtime representation, and lower isolated-process peak RSS. The encoder/tokenizer remain part of B's measured path; offline fit and compilation costs are separate.
- **H3:** NOT_TESTED in R10. H3 requires a separate comparison to an adequately tuned lightweight neural graph/path baseline; prior Task 19 H3 is reported separately and does not transfer to this generated task.

## H/T/D/C/U

- **H:** H1/H2 as above, separately. O must yield exact graph-oracle answers on all generated records or the generator/answer oracle is invalid.
- **T:** Generate fixed-count train, validation, and test stories using three disjoint, preregistered PRNG seeds. Each graph is a small grid path with two leaf distractors, 5–6 named locations, one source-target route, and all ordered distinct node-pair queries. Facts describe each adjacent pair. Train contains canonical phrases only. Validation is a development screen with canonical and paraphrase variants and cannot modify any frozen rule. Test contains only held-out paraphrase template IDs and is generated/scored once after code and protocol are committed. Each generated row includes generator seed, story ID, node coordinates (audit only), facts, queries, gold route, and template ID. The deployed inputs omit coordinates and gold routes.
- **Representation/runtime groups:** A exact parser for canonical cue phrases; B frozen `distilbert/distilbert-base-uncased` at revision `12040accade4e8a0f71eabdb258fecc2e7e948be` plus a four-class linear direction head trained on canonical training facts; C a deterministic phrase-table compiler populated by B's predictions on each preregistered masked cue/template string (labels are not supplied to C); O exact gold edges and a separately coded BFS oracle for generator integrity. A/B/C all feed the same project-authored path enumerator with a fixed 10,000-expansion bound and shortest-path then lexicographic tie rule; generated graphs are trees, so the path is unique. Include fact parsing/tokenization, relation classification/table lookup, graph construction, search, and answer serialization in complete-path timing.
- **D (H1):** Three classifier seeds `{17,23,41}`. Compute exact direction-sequence accuracy and per-edge macro-F1. Hierarchical bootstrap resamples model seeds then story IDs (10,000 draws, RNG seed `20261204`). PASS if B−A ≥10 pp, lower 95% CI >0, B accuracy ≥0.95, and O=1.0. FAIL if gain CI upper bound ≤0 or B<0.85; otherwise UNCERTAIN. If O<1.0, classify the entire study INVALID_GENERATOR_OR_ORACLE and do not interpret H1/H2.
- **D (H2):** Paired story accuracy difference B−C with seed/story bootstrap. PASS if absolute B−C ≤1.0 pp and 95% CI is within ±1.0 pp; complete-path median latency ratio B/C ≥2 and lower 95% story-bootstrap bound ≥2; C bytes < B bytes; C isolated-process peak RSS < B. FAIL if point gap >1 pp, upper speed CI <2, or deterministic size gate fails; otherwise UNCERTAIN. Memory values must come from isolated fresh processes per route, and the verifier confirms the measured process command and route. Never infer RSS from parent/child cumulative process accounting.
- **C:** Synthetic, tiny finite grammar; bAbI-inspired task semantics rather than official benchmark. Entity spans, query parsing, and graph topology are controlled and not learned. DistilBERT pretraining may include related spatial language; exact checkpoint training corpus cannot be audited. The phrase-table compiler is limited to this fixed vocabulary and does not demonstrate open-vocabulary transfer. B's test paraphrase performance is not natural-language generalization.
- **U:** One generated grid-world family, one fixed set of six location names, bounded path sizes, fixed templates, one CPU environment, three head seeds. No historical-causation inference, real-text generalization, energy result, broad scalability claim, or H3 claim. This study cannot explain the Task 19 generator's historical benchmark score.

## Frozen generation and phrase inventory

Implement the source-level task semantics independently: a random self-avoiding direction chain forms the target route; two decoys attach as leaves at vacant neighboring grid cells; use only generated vertices, with distinct names sampled from a fixed six-location vocabulary. Because the graph is a tree, all ordered node pairs have unique paths. Reject a candidate story if coordinates collide, decoy placement fails, or graph/tree invariants fail. Store no test labels in deployed input files. Train examples use only the canonical four cue forms. The validation/test paraphrase inventory is frozen before generation:

| Template ID | North | South | East | West |
|---|---|---|---|---|
| P1 | above | below | to the right of | to the left of |
| P2 | located north of | located south of | located east of | located west of |
| P3 | situated to the north of | situated to the south of | situated to the east of | situated to the west of |
| P4 | lies north of | lies south of | lies east of | lies west of |
| P5 | positioned above | positioned below | positioned right of | positioned left of |

Use `The SUBJECT is CUE the OBJECT.` as the common sentence shell. In test, each story receives one P1–P5 template chosen by a deterministic seed, and every fact in that story uses the same template. Test template assignment is balanced. Train facts use `The SUBJECT is DIRECTION of the OBJECT.` only. Questions use one fixed surface grammar and are unchanged across routes.

## Cost accounting and run contract

Use the frozen DistilBERT revision above, Apache-2.0 per the pinned model card, as an offline contextual teacher/feature extractor. Fit a linear four-way head on frozen first-token embeddings from canonical training facts, three seeds, 100 epochs maximum, batch 32, AdamW 0.01, weight decay 0.01; stop early only on an internal story-grouped train holdout. The validation set is a candidate screen only. Before test, candidate must reach B ≥0.85 exact path accuracy on validation paraphrases and O=1.0. If it does not, preserve the failure and do not score the test.

Record generator and model seeds, exact code commit, data-manifest and split hashes, hardware/OS/CPU affinity/thread count, precision/backend, per-story predictions and raw timing repetitions, model/table file sizes, isolated-process RSS, offline training/compilation durations, and checksums. The test runner must assert a clean registered commit, refuse overwrite, generate test only after the manifest/protocol/code are frozen, and invoke each runtime route in a separate process. Verifier must independently regenerate the synthetic inputs from config, independently derive gold paths/graph invariants, reload B's fitted heads and pinned encoder, recompute A/B/C/O outputs, bootstrap statistics, timing summaries and hashes. Preserve all failures and amendments. No network service or paid API is used.

## Decision and next step

This is not yet executed. First implement generator, train/validation feasibility, and an independent verifier without test access; verify the source-aligned invariants and candidate adequacy on the frozen validation stories. Only then commit the locked runner/protocol and perform one test evaluation. If B is inadequate or O fails, record the correct status and move to a materially different candidate. Keep overall goal active regardless of the single-cycle result.
