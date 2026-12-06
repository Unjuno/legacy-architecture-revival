# R40b: attention-free event-student transfer on fresh bAbI Task 3 test stories

Registered 2026-12-06, before reading or hashing the official `qa3_test.txt` member. Status: **PREREGISTERED / NOT_RUN**. This is a separate H2-only confirmation study. It does not reopen or tune on R40 validation and does not authorize H1 or H3 claims.

## Motivation and boundary

R40 froze a spaCy event parser teacher path D and train-distilled character n-gram event student C, then scored the official validation member once. Both scored 100% exact answers. R40 H2 was left NOT_RUN because its worker guard imported the spaCy model in every measured subprocess, contaminating the claimed runtime-module and isolated-RSS comparison. R40's F/G direct-answer MLP scored only 24–28%, below its fixed 95% H3 adequacy gate. See [R40 report](../results/r40_babi_task03_h1_h2_h3_20261205_r1/README.md) and [post-run status correction](R40_POSTRUN_ADJUDICATION.md).

R40b tests only whether already-frozen C transfers the D event-extraction behavior to one fresh, official test split while reducing full-path CPU latency, artifact size and isolated RSS. Models, feature maps, event schema, state executor Q and decisions remain fixed. No test-based fitting, calibration, model selection, threshold changes, or code changes are allowed after the test is opened. This tests a bAbI Task 3 event-state operationalization, not source-faithful FAUSTUS, open-domain semantics, or a historical failure cause.

Primary task source: Weston et al. (2015), *Towards AI-Complete Question Answering: A Set of Prerequisite Toy Tasks*, arXiv [1502.05698](https://arxiv.org/abs/1502.05698), DOI [10.48550/arXiv.1502.05698](https://doi.org/10.48550/arXiv.1502.05698), §3/Table 1 and §5. The archived source is the CC BY 3.0 English bAbI v1.2 release; R40 pins the archive SHA-256 and attribution. The task is synthetic, template-based, and has a small answer vocabulary.

## H / T / D / C / U

- **H (H2):** For each of the three frozen C seeds, the attention-free character 3–5-gram event student plus fixed Q retains D's test exact-answer accuracy within 1 percentage point, with a paired story-cluster 95% CI upper bound on `D − C` ≤1 pp; the lower bound of the paired complete-path latency speedup `D/C` is ≥2×; C's serialized model bytes and isolated-worker peak RSS are no greater than D's; independent replay passes; and C loads neither spaCy nor an attention/Transformer stack in its runtime process.
- **T:** Use only the already-frozen train-fitted D/C artifacts and exact R40 dependency/model revisions. After this plan and all new runner, verifier, analysis and configs are committed, hash only the official `tasks_1-20_v1-2/en-valid/qa3_test.txt` member from the source archive as bytes. Commit the test SHA, byte length and source/member identity before decoding or scoring. Run D once and each C seed once on that test member; save per-query outputs and raw latency samples. Independently replay each prediction from the same archived test member and frozen models. Bootstrap 10,000 paired story clusters with seed `401041`; use one story as the resampling unit, preserving all its queries. Include query parsing, raw pre-query fact handling, event extraction, Q state transitions and answer decoding in latency. Measure peak RSS in separately launched fresh processes; report process startup/model-load costs separately and do not hide them from the end-to-end cost discussion. Record exact environment, thread limits, precision, backend, CPU governor/frequency availability and energy as NOT_MEASURED where no meter exists.
- **D:** `PASS` only if D achieves ≥95% exact accuracy, all three C seeds independently meet the ≤1 pp paired quality-retention bound, ≥2× speed lower-CI bound, bytes/RSS constraints and attention/spaCy-free runtime check, and all input/prediction/replay integrity checks pass. `FAIL` if a frozen criterion is missed with a valid run. `UNCERTAIN` for intervals crossing a threshold, inadequate sample/resource measurement, or unresolved source inconsistency. `NOT_RUN` if a pre-scoring integrity or implementation gate fails. No H3 comparison is made because R40's MLP did not pass validation adequacy.
- **C:** bAbI Task 3 is synthetic and linguistically templated; the lexical grammar and spaCy parser may both exploit repeated forms. C is distilled from the same D and is not independent semantic supervision. Public test data may be in pretraining corpora, though R40's task stories are generated. Single CPU/backend results can favor these Python implementations; startup and data-cache effects can alter speed. Three learned seeds and one test release limit generalization.
- **U:** This study does not test H1 (B did not improve over A on R40 validation), H3, language tasks outside this simulator, new event schemas, recursive proof search, dynamic knowledge updates, energy, or historical causation. Offline train/teacher/student costs are sunk R40 costs and are reported separately; this confirmation measures serving break-even only at the fixed test workload and does not claim total lifecycle savings.

## Frozen routes and cost rules

- **D:** pinned spaCy `en_core_web_sm` 3.8.0 → frozen deterministic role decoder → fixed event-state Q → answer.
- **C:** frozen character 3–5-gram event-role student from R40 → the same Q → answer. It must run in a separate worker that does not import spaCy, Torch, Transformers, or attention components. The parent may validate the frozen model/environment; parent setup is not charged as C's measured worker RSS. Each worker's full Python/import path, parsing, Q and answer decoding is measured and archived.
- Exact R40 training/model artifacts are loaded read-only from `results/r40_babi_task03_h1_h2_h3_20261205_r1/`; their checksums are recorded. No retraining or refitting is permitted.
- Quality uses exact answer correctness. Abstentions and unparseable events count incorrect. Runtime RSS includes worker imports, model loading and processing. Model bytes means serialized learned model artifact; report shared Q/code bytes separately for both routes. Any input cache is forbidden unless it is built and charged identically.

## Freeze and execution sequence

1. Commit this preregistration, independent verifier, runner, analysis/adjudicator and synthetic-only mechanics fixtures. No official test bytes may be read during this implementation stage.
2. Verify the original R40 manifest/code, R40 result checksums, D/C artifact hashes and the installed R40 dependency/model closure. Record a source/code amendment manifest for the new R40b scripts.
3. Run only project-authored synthetic fixtures. Verify D/C event tuples and answers, test-query isolation, story-boundary behavior, future-fact exclusion, worker module imports, fresh-process isolation, serialized artifact accounting, paired timing capture and bootstrap replay.
4. After code review passes, hash the official test member only as bytes, save member length/hash/source archive identity, and commit this test-input manifest before any test decoding or score computation.
5. Score the official test once with no concurrent timed jobs. Immediately run bootstrap, independent replay, isolated memory checks and frozen H2 adjudication. Do not rerun test scoring. Preserve any failed invocation and stop with `NOT_RUN` or `UNCERTAIN` as appropriate.
6. Save raw outputs, timing samples, per-seed reports, environment, cost records, hashes and negative results. Update the R40b report, README, status and agenda. Keep the overall research objective ACTIVE.

## Source/reproducibility record

- R40 frozen code/data manifest: `experiments/babi_task03_h1_h2_h3/freeze_manifest.json`; frozen code commit `7193367`.
- R40 run: `results/r40_babi_task03_h1_h2_h3_20261205_r1/`; report and source hashes are retained there.
- Source archive member path: `tasks_1-20_v1-2/en-valid/qa3_test.txt`. Hash/size are deliberately not recorded in this plan; they are to be generated and committed after the code freeze and before the first decode/score.
- Test remains unopened at registration. The overall research goal remains **ACTIVE** regardless of this study's result.

## Pre-test environment-hash amendment 001 (2026-12-06)

During reconstruction of the pinned R40 CPU environment, its original freeze checker rejected the exact official model wheel (SHA-256 `1932429db727d4bff3deed6b34cfc05df17794f4a52eeb26cf8928f7c1a0fb85`). The R40 manifest's `model_tree_sha256` includes generated Python `__pycache__/*.pyc` files; their code-object filenames vary with the virtual-environment path. The wheel itself is byte-identical, and the installed model package's canonical file-tree hash excluding `__pycache__` is `790f7d5c235e1667bda3fce5cad75fbbb2958d5b147702024cd948d494602502`, matching the wheel contents. This is an environment-verification portability defect, not a test-data issue.

For R40b only, verify all R40 frozen source-code hashes, train/archive hashes, exact locked package versions, spaCy/model versions, the published wheel SHA, and this canonical model-tree hash excluding generated bytecode. Do not modify the R40 manifest or reinterpret its validation result. The R40b test-score thresholds, routes, source member, and one-time access rule are unchanged. The failed original checker invocation and hashes are recorded in the R40b environment report. This amendment was made before any test member bytes were read or hashed.
