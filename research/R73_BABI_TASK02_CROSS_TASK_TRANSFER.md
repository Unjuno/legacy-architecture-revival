# R73 bAbI Task 2 cross-task event-parser transfer

Registered 2026-12-06 before opening any Task 2 train, validation, or test payload. Candidate metadata were read from the already rights-audited v1.2 tar index only. Task 2 has not previously been opened in this repository. Status: **PREREGISTERED / VALIDATION_NOT_RUN**. Overall research objective remains ACTIVE.

## Objective and hypotheses

- **H1:** Holding the event-to-current-location state updater fixed, the R40 Task 3 hard-distilled event parser C improves answer quality over the R40 source-pattern lexical event parser A on Task 2 natural-language movement facts.
- **H2:** The frozen Task 3 student C transfers to the Task 2 question/runtime path, retaining the spaCy event teacher D within 1 percentage point while achieving at least 2x end-to-end per-query speed and lower model bytes/peak RSS without loading spaCy, Torch, Transformers or attention.
- **H3:** NOT TESTED in R73. No direct-answer neural baseline is fit or compared. A later H3 requires its own preregistration and an adequate Task 2 validation baseline.

This is cross-task transfer within one generated benchmark and related movement language, not template-OOD or natural-document extraction. It tests a learned text-to-event representation and a fixed event-state runtime; it does not test historical cause.

## Source boundary and provenance

- Primary source: Weston et al. (2015), *Towards AI-Complete Question Answering: A Set of Prerequisite Toy Tasks*, arXiv:1502.05698, DOI `10.48550/arXiv.1502.05698`. The original benchmark describes a suite of generated supporting-fact QA tasks, including two-supporting-fact reasoning.
- Data: Facebook, Inc., bAbI tasks v1.2, source archive `data/third_party/babi_v1.2/tasks_1-20_v1-2.tar.gz`, SHA-256 `0364ebde659f14d11bc21744516c5ec49d3d06cb692733f66680771244998898`; embedded CC BY 3.0 is preserved in `data/third_party/babi_v1.2/LICENSE.txt`.
- Task 2 split boundary: use only `tasks_1-20_v1-2/en-valid/qa2_valid.txt` for candidate adequacy, and only `tasks_1-20_v1-2/en-valid/qa2_test.txt` for a gated one-time confirmation. Do not read Task 2 train or any other Task 2 variant. Test bytes remain closed until validation adjudication and a separate committed SHA/size manifest.
- Reused model artifacts are the three immutable R40 `EventStudent` checkpoints trained on Task 3 train data, seeds 4101/4102/4103. Frozen identities are 40,445 bytes each: seed 4101 SHA-256 `8f9fca5ee733878bd32a78ceba2e2ae4448a43dcae73323a5299010003e30a79`; 4102 `0f7549b9c1fe07f0533e8b21e207e1973e626bfaba7a45b49312882ede1061e2`; 4103 `d063f92ec6bf16cd3cb0a987692f5a8fb73f9941d4a4e431d377010e04ee893c`. No Task 2 fitting or update is allowed.
- The metadata-only checkpoint inspection environment deviation is documented before any Task 2 payload access in [amendment 001](R73_AMENDMENT_001.md); execution remains pinned to the original R40 environment.

## Methods and complete inference path

- **A:** frozen R40 lexical pattern event parser.
- **D:** frozen deterministic spaCy dependency event parser at spaCy/model 3.8.0 from the R40 lock.
- **C:** frozen R40 hard-distilled event parser checkpoints, one per seed.
- Each route receives raw story facts and the question. It parses the question `Where is X?`, extracts only preceding story facts to typed movement events, updates `actor -> current location`, retrieves the answer, and emits it. Gold answer/support IDs are never model inputs. The same state update/query decoder is used for A, D and C.
- For every query, rebuild state from the story's preceding facts. The full per-query path includes query parsing, all visible fact parsing, event-state updates and answer lookup. Report worker startup/model-load wall time separately and alongside end-to-end query latency; both speed summaries must meet the gate. Batch size 1; single-thread execution; no parallel timing.
- Report exact match, paired story-cluster quality intervals, p50/p95 latency, full-route throughput, startup-inclusive worker time, artifact bytes, process peak RSS, dependency inventory and offline-cost provenance. Energy is NOT_MEASURED unless a valid instrument exists.

## H / T / D / C / U

- **H1 H:** C yields at least a 5 pp answer-accuracy gain over A with a paired story-bootstrap 95% CI lower bound above 0 pp, using the fixed updater/decoder.
- **H1 T:** On Task 2 validation, run A/D/C once. The H1 test candidate gate is D accuracy ≥95%, A accuracy <99.5%, mean C−A lift ≥5 pp and paired story-bootstrap 95% CI lower bound >0. Only if all four pass, freeze the Task 2 test member, then score A and all C seeds once. The test H1 gate is mean C−A lift ≥5 pp and paired story-bootstrap 95% CI lower bound >0.
- **H1 D:** If A is at ceiling (≥99.5%) on validation, H1 is `NOT_INFORMATIVE_CEILING` and no H1 success may be claimed. If the other candidate conditions fail, H1 is `NOT_RUN_VALIDATION_GATE`. Otherwise test H1 passes only at the stated accuracy/CI gate; else FAIL/UNCERTAIN as defined below.
- **H2 H:** Every C seed retains D within the 1 pp quality-loss margin and is ≥2x faster end-to-end on the entire per-query path, with no larger model artifact or isolated peak RSS than D.
- **H2 T:** On validation, measure D and all C seeds on the same stories. Before any test bytes are read, require D validation accuracy ≥95%; for each C seed, the 95% upper bound on paired D−C story-cluster loss ≤1 pp, the 95% lower bound on paired D/C per-query latency ≥2x, and startup-inclusive D/C worker wall ratio ≥2x; C artifact bytes and peak RSS must each be ≤D. C must load none of spaCy/Torch/Transformers/attention. If validation gates pass, freeze test member bytes, commit its source manifest and final code hashes, then score D and each C seed once.
- **H2 D:** The test H2 gate is the same quality, per-query speed CI, startup wall ratio, size, memory and dependency criteria. Report each seed and all seed cells; a favorable average cannot hide a failing seed. If Task 2 validation gates fail, H2 is `NOT_RUN_VALIDATION_GATE` and the Task 2 test member stays unopened.
- **C:** Task 2 and Task 3 are generated from the same benchmark family and share entity/action wording. This is cross-task rather than natural-language/OOD transfer. R40's student may already have seen similar event templates during Task 3 training. A regex baseline may cover all Task 2 movement sentences; then H1 may be ceiling-limited. spaCy is a moderate teacher, not a current frontier model.
- **U:** No Task 2 payload has been read yet. The exact query/fact schema, sample count, event/parser coverage and validation adequacy are unknown. The independent verifier must reconstruct examples from the archived source and replay saved predictions without loading hidden text from result files. H3 and historical failure causes remain out of scope.

## Statistical, preservation and stop rules

Use 10,000 paired story-cluster bootstrap draws, seed `7302`, and percentile 95% intervals. Preserve prediction rows by story/query index and hashes, with no story/question text in timing/prediction output. Any parser failure or abstention counts as an incorrect answer. Do not tune, refit, expand the verb inventory, alter thresholds or rerun after validation or test outcomes. Preserve every attempted archive. Keep Task 2 `qa2_test.txt` bytes unopened until all validation criteria, code hashes, test member path, thresholds and analysis script are committed. Recheck the CC BY attribution and source hashes. Report the full runtime path, hardware/OS/CPU/thread conditions, batch size, numeric precision and software/backend versions. If energy is not instrumented, report NOT_MEASURED.

## Validation execution and gated test

First implement and commit the validation runner, worker, analyzer and independent verifier. Reproduce in the R40 pinned environment (`/tmp/r40b-venv`; Python 3.12.14, NumPy 1.26.4, scikit-learn 1.6.1, spaCy 3.8.0 and the frozen model wheel). The validation command may read only `qa2_valid.txt` and must refuse any other member. The test-freeze utility is separate and may be run only after the registered validation gate passes. At that point, freeze only the test member's byte length/SHA-256, commit it, and score exactly once.

## Status and next research

R73 tests H1/H2 only. Regardless of its outcome, the overall Legacy Architecture Revival goal remains **ACTIVE**. A future H3 will require a competent direct-answer neural baseline on the same Task 2 split and a separate adequacy/test protocol. If R73 is informative, continue with a distinct task/linguistic condition or broader transfer; do not present one bAbI result as overall completion.

## R73 execution adjudication

The Task 2 validation candidate was run, but its runtime queried actor location for `Where is X?` and omitted the required object-location state. All five routes returned null on all 100 validation questions; event-fact unparsed counts were zero. The teacher gate fails at 0%, so H1/H2 are `NOT_RUN_VALIDATION_GATE`, not negative architecture results. The Task 2 test member remains unopened. The post-run bootstrap serialization defect and audit-tool correction are documented in [amendment 002](R73_AMENDMENT_002.md), [r1 archive](../results/r73_task02_validation_20261206_r1/README.md), and [independent adjudication](../results/r73_task02_validation_20261206_r1_adjudication_r2/README.md). A distinct object-location runtime study needs new preregistration; any use of the already opened validation rows must be declared as development.

## R73 post-run preservation note

The R73 r1 analysis and empty `bootstrap_draws.jsonl` are retained exactly as written; its runner failed after the preliminary analysis due to a finalizer defect. The separate r2 adjudication checks the source rows, hashes and saved predictions, but does not reconstruct missing R73 bootstrap evidence. R74 is a separately preregistered development run on the already-opened validation rows; it is not a repair of R73 and does not convert R73's 0/100 caused by the Task 3/Task 2 semantic mismatch into evidence about H1/H2.
