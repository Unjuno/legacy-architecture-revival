# R40 bAbI Task 3 representation and execution comparison

Status: **AMENDED TRAIN-ONLY DESIGN — IMPLEMENTATION NOT_FROZEN; NO VALIDATION/TEST ACCESS.** Candidate feasibility for Task 3 passed only in an adaptive train-only screen (R39). This protocol is a separate H1/H2/H3 study. After train-only mechanics debugging, Q is clarified to use only facts preceding the query and the most recent carried-object transition into the queried destination before that query. Earlier implementations that read future facts or selected the first-ever destination crossing are preserved as invalid attempts. Do not fit learned models, inspect validation, or open test until the full runner, independent verifier, dependency lock and validation hash are committed.

Initial resource snapshot on 2026-12-05: 5 logical CPU cores (`nproc`), 17 GiB RAM (16 GiB available), 16 GiB free workspace storage; `nvidia-smi` unavailable. A dedicated CPU venv now contains spaCy 3.8.0, scikit-learn 1.6.1, NumPy 1.26.4 and the pinned transitive environment in `experiments/babi_task03_h1_h2_h3/requirements-lock.txt`. The official model wheel SHA is recorded above. Re-record actual hardware, clock policy and package inventory during the benchmark.

## Primary source and implementation scope

Weston et al. (2015), *Towards AI-Complete Question Answering*, arXiv [1502.05698](https://arxiv.org/abs/1502.05698), DOI [10.48550/arXiv.1502.05698](https://doi.org/10.48550/arXiv.1502.05698). §3 p. 4 / Table 1 define Task 3 as three-supporting-fact QA; §5 pp. 7–8 report the importance of more than two memory hops and the effect of adaptive memory. The authors caution that the data are generated from a small-vocabulary simulation (§4 p. 6; §6 p. 9). This experiment therefore tests the bounded mechanism/task combination, not natural-text generalization or historical failure causes.

Modern representation extractor candidate: Explosion `en_core_web_sm` 3.8.0, pinned CPU English pipeline, MIT license, 12 MB model artifact; official release provides wheel SHA-256 `1932429db727d4bff3deed6b34cfc05df17794f4a52eeb26cf8928f7c1a0fb85` and model SHA-256 `14a2f31bc476af87019819ea8c9948fabdfd473a442edd6b1cba62bf0c2c0f55`. Its components include tok2vec, tagger, dependency parser and lemmatizer. spaCy package version, Python wheel hashes and model load path must be frozen in the implementation commit. Public primary model card/release: https://github.com/explosion/spacy-models/releases/tag/en_core_web_sm-3.8.0 ; documentation: https://spacy.io/models/en#en_core_web_sm . No hosted inference or paid API.

The experiment uses the archived CC BY 3.0 English `train` and official `valid` members only. The official test remains closed until a separate test-confirmation plan is frozen. All splits and bootstrap resampling are grouped by story. The stored support IDs are diagnostic-only; they are excluded from all executable inputs and timing paths.

## Fixed mechanism and representation arms

The common classical executor `Q` is a deterministic event-state store: process parsed pickup, actor-movement and drop events in story order; maintain current actor/object locations and carrying state; answer “Where was the X before the Y?” by resolving the event chain immediately before the referenced destination arrival that supports the query. In this source, the support chain is the latest prior pickup of X and latest prior move to Y; the object answer is its location immediately before that move. Do not use any event after the query line. A's fixed lexical extractor also recognizes the source grammar's complete causal cue (`picked up`/`got`/`took` → carrier movement → destination arrival); parser Q is stateful and may not consult the support annotations. The train screen's destination-only matching is a coarse mechanics proxy, not the frozen semantic definition for H1/H2/H3. Implement and fixture-audit the explicit event-chain query semantics independently before any validation access. Q is frozen across arms.

| Group | Representation/training | Runtime path | Role |
|---|---|---|---|
| A | Frozen lexical event grammar and hand-coded verb/argument mapping | Raw text → lexical tuples → Q → answer | Classical surface representation |
| B | Frozen spaCy 3.8.0 dependency/lemma representation plus a committed deterministic role decoder | Raw text → spaCy → tuples → Q → answer | Modern representation with fixed Q |
| C | Character 3–5-gram linear event-role student distilled from B's train-only tuples | Raw text → compact student → tuples → Q → answer | H2 compact structured transfer |
| D | B full path, treated as the teacher reference for H2 | Same as B | Teacher system; not a distinct architecture from B |
| E | Character 3–5-gram event-role model trained directly on A's train-only pseudo-labels | Raw text → supervised role model → tuples → Q → answer | Directly learned light representation |
| F | One-hidden-layer MLP predicting the answer directly from raw story plus question; no support IDs | Raw text → 2–5 character hashing (2^14 bins) → 64-unit ReLU MLP → answer | H3 lightweight neural baseline |
| G | Same compact direct answer model trained on D train-only one-hot answer distributions (hard labels; Q is deterministic) | Raw text → 2–5 character hashing (2^14 bins) → 64-unit ReLU student MLP → answer | Direct distillation diagnostic |
| O | Gold answer / ideal event-state oracle, excluded from all practical-quality and efficiency claims | Diagnostic only | Separates executor ceiling from extraction errors |

The answer/event decoders must be deterministic at inference. Any unrecognized event is an explicit abstention and counts as incorrect in exact answer accuracy. No feature head, event schema, lexicon or threshold may be changed after validation is inspected.

## Hypotheses

- **H1 — fixed-executor representation effect:** With Q unchanged, compare A versus B on the same official validation stories. **D:** H1 passes only if B exceeds A by at least 1 percentage point, the story-cluster paired-bootstrap 95% interval excludes zero, B reaches at least 95% exact accuracy, and complete event extraction coverage is at least 95%. Otherwise report FAIL or UNCERTAIN as registered. This is representation evidence only.
- **H2 — compact transfer:** Compare C to D on identical validation inputs. **D:** pass only if C's mean exact-accuracy loss is no more than 1 percentage point (paired story-bootstrap 95% lower bound ≥−1 pp), complete-path single-example CPU latency is at least 2× faster (bootstrap lower bound ≥2×), model bytes and peak RSS do not exceed D, and C's runtime contains no attention or spaCy dependency. Report offline teacher inference, distillation/training and compilation cost separately. H2 does not depend on H1 passing.
- **H3 — classical executor versus light neural model:** Compare D against F on the same raw text, training examples, validation stories and CPU host. **D:** F must first pass comparator adequacy at ≥95% validation accuracy; if it does not, H3 is NOT_RUN/INCONCLUSIVE. Conditional on adequacy, Q's path passes only if it is within 1 pp of F (paired story-bootstrap lower bound ≥−1 pp), at least 2× faster end-to-end (95% lower bound ≥2×), and no larger in model bytes or peak RSS. This is task- and implementation-specific, not general architecture evidence.

O is a diagnostic ceiling only and may not be reported as a deployable result. H1, H2 and H3 decisions remain independent. All runs use three fixed seeds for learned groups, fixed split files, and paired bootstrap resampling by story (10,000 draws, seed `401040`). Report per-seed results and pooled summaries.

## Cost and audit requirements

Measure batch-size-1 end-to-end CPU p50/p95 latency, throughput, process peak RSS, model/artifact bytes, exact accuracy, event extraction coverage and abstentions. Include tokenizer/parser, graph construction/state update, answer decoding and any feature cache construction in the full path. Record CPU model, available cores, OS, Python, thread counts, clock/governor where accessible, batch size, numeric precision and backend. Energy is NOT_RUN unless a usable meter exists. Separate offline teacher feature generation, model fitting, distillation and compilation costs.

Independent audit must reparse the official train/valid files, verify exact source hashes/story partitioning, regenerate each method's canonical event tuples, compare them to frozen outputs, and recompute every answer, accuracy, latency summary, memory/model-size summary and bootstrap interval. Preserve failures and intermediate attempts. The test set is not generated, extracted or read in R40.

## Confounds and uncertainty

- Task 3 has a six-token answer vocabulary and repeated train query/support tuples (242 repeats in the R39 train profile); report duplicate rates and group by story to prevent leakage.
- The lexical parser may be near ceiling because the simulator controls language. H1 can be unsupported even if Q is correct; that is evidence against this task as a representation-bottleneck demonstration.
- spaCy is an external pretrained parser and contributes full runtime cost to B/D. Its training corpora may overlap generic web/book language, but the synthetic benchmark's specific stories are not assumed blind to pretraining.
- Pseudo-labels for C/E are outputs of frozen A/B parsers, not expert semantic annotations. A student can only be credited for retaining system answers and resources, not for independently learning event semantics.
- Q models Task 3's ordered event-state semantics, not a faithful historical Marker Passing or FAUSTUS reproduction. No result identifies why earlier architectures failed.
- If spaCy, the weak-label parser or F fails an audit/adequacy gate, preserve that result; do not substitute a new teacher, change a split or tune validation without a newly committed protocol.

## Freeze gate

Before reading validation records, freeze (1) the archived source/train identity and validation member path, (2) event grammar and query-chain Q semantics, (3) A–O runner and pinned dependency/model artifact hashes, (4) independent verifier and fixtures, (5) exact CPU benchmark harness and (6) this amended plan. Then compute and commit the validation-member SHA-256 in a metadata-only step before parsing its contents or fitting/benchmarking any model. First run only the preregistered train mechanics/fit pipeline and validation once per frozen screen. Keep the test closed. A separate confirmatory plan is required before any test access. Overall research goal remains active regardless of R40 outcomes.


## Post-screen semantic audit amendment (2026-12-05)

The archived A+Q train screen is exploratory and remains unchanged. A separate read-only diagnostic over its 900 questions found exactly one annotated support event moving to the queried destination per question (900/900); in all 900, the gold location occurs among locations in the support set, and 711 support sets contain a target-object drop event. This is consistent with a deterministic location-state task but does not establish that the chosen Q exactly reconstructs the generator's intended proof path, nor that A has a representation advantage. The support annotations were not exposed to A or Q. Any H1/H2/H3 continuation must use query-time event state, preserve these diagnostics as non-evaluative, and add fixtures for repeated visits, first visit, dropped/reacquired object, and same-destination distractor events. No validation/test rows have been read.


The prior instruction in this plan to compute a validation-member digest is superseded until the runner, independent verifier, all registered arms and exact dependencies are implemented and frozen. Hashing metadata alone does not reveal examples, but the current priority is to complete and review the freezeable experiment before any validation access.

## Train-only representation implementation audit (2026-12-05)

A separate train-only parser parity run is archived at `results/r40_spacy_train_representation_20261205_r1/`: A and spaCy B each parse 13,242/13,242 facts and produce identical canonical tuples. This verifies implementation/schema parity only; it is not model fitting, held-out performance, an H1 decision, or a latency comparison. The first dependency pin (NumPy 2.0.2) produced a spaCy ABI import error; corrected NumPy 1.26.4 plus `click==8.1.8` and the complete captured environment lock now import successfully. The official model wheel digest matches the value above. Do not open validation until all registered arms, independent full-path audit, and benchmark are complete.


## Direct-answer baseline implementation (pre-fit)

Groups F and G now have an implementation draft in `experiments/babi_task03_h1_h2_h3/models.py`: fixed character 2–5-gram hashing into 2^14 bins, one 64-unit ReLU MLP layer, Adam, 150 epochs maximum, no early stopping. F labels are train gold answers; G labels are D's train predictions, which are one-hot distributions because D/Q is deterministic. Both use raw facts strictly before the query plus the question; support IDs and future facts are excluded. This is an implementation specification only. No F/G model has been fitted, and the adequacy gate remains unopened.


### F/G capacity amendment (before fit/evaluation)

The initial F/G draft used 2^18 hash bins × 128 hidden units, implying about 33.6 million input weights (~134 MB in float32), which was too large to call a lightweight comparator. Before fitting or validation access, this was reduced to 2^14 bins × 64 hidden units (~1.05 million input weights/~4.2 MB float32, excluding small biases/output layer). The same frozen design applies to F and G. The 95% validation adequacy gate is unchanged; if this smaller baseline misses it, H3 is NOT_RUN/inconclusive.


## Full-path implementation draft (pre-freeze)

The current drafts are `scripts/run_r40_babi_task03.py` (A–O fitting/evaluation, with each method/seed in a fresh subprocess), `scripts/verify_r40_babi_task03.py` (independent source/event/Q/model replay plus row/metric consistency), `scripts/benchmark_r40_babi_task03.py` (host/package/clock and isolated-worker RSS/latency metadata), `scripts/analyze_r40_babi_task03.py` (registered story-cluster bootstrap and H1/H2/H3 gates), `scripts/create_r40_freeze_manifest.py` (code hashes and metadata-only validation-member digest), and `scripts/finalize_r40_archive.py` (immutable result checksums). `scripts/smoke_r40_implementations.py` is run only on project-authored fixtures and its output is separately archived; this smoke is not used as benchmark evidence. The runner includes query parsing, event extraction, Q and answer prediction in symbolic per-query latency; the direct model path includes raw pre-query input assembly, feature hashing and prediction. Support annotations remain output-only diagnostics. At this plan revision, the synthetic implementation smoke passes (with small-sample MLP warnings preserved), but no benchmark model has been fitted or evaluated. The manifest is absent, and both runner and verifier intentionally fail closed until the full source/model/code freeze is committed.
