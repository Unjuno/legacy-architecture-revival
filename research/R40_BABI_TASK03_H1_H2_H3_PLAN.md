# R40 bAbI Task 3 representation and execution comparison

Status: **PREREGISTERED DESIGN — IMPLEMENTATION NOT_FROZEN; NO VALIDATION/TEST ACCESS.** Candidate feasibility for Task 3 passed only in an adaptive train-only screen (R39). This protocol is a separate H1/H2/H3 study. Do not fit models, inspect validation, or open test until the runner, parser, independent verifier, dependencies, and split hashes are committed.

Resource snapshot on 2026-12-05: 5 logical CPU cores (`nproc`), 17 GiB RAM (16 GiB available), 16 GiB free workspace storage; PyTorch/Transformers/spaCy are not present in the active Python runtime and `nvidia-smi` is unavailable. Plan a CPU-only, pinned spaCy install and verify package/model hashes before any split access. Re-record actual hardware, clock policy and package inventory during the benchmark.

## Primary source and implementation scope

Weston et al. (2015), *Towards AI-Complete Question Answering*, arXiv [1502.05698](https://arxiv.org/abs/1502.05698), DOI [10.48550/arXiv.1502.05698](https://doi.org/10.48550/arXiv.1502.05698). §3 p. 4 / Table 1 define Task 3 as three-supporting-fact QA; §5 pp. 7–8 report the importance of more than two memory hops and the effect of adaptive memory. The authors caution that the data are generated from a small-vocabulary simulation (§4 p. 6; §6 p. 9). This experiment therefore tests the bounded mechanism/task combination, not natural-text generalization or historical failure causes.

Modern representation extractor candidate: Explosion `en_core_web_sm` 3.8.0, pinned CPU English pipeline, MIT license, 12 MB model artifact; official release provides wheel SHA-256 `1932429db727d4bff3deed6b34cfc05df17794f4a52eeb26cf8928f7c1a0fb85` and model SHA-256 `14a2f31bc476af87019819ea8c9948fabdfd473a442edd6b1cba62bf0c2c0f55`. Its components include tok2vec, tagger, dependency parser and lemmatizer. spaCy package version, Python wheel hashes and model load path must be frozen in the implementation commit. Public primary model card/release: https://github.com/explosion/spacy-models/releases/tag/en_core_web_sm-3.8.0 ; documentation: https://spacy.io/models/en#en_core_web_sm . No hosted inference or paid API.

The experiment uses the archived CC BY 3.0 English `train` and official `valid` members only. The official test remains closed until a separate test-confirmation plan is frozen. All splits and bootstrap resampling are grouped by story. The stored support IDs are diagnostic-only; they are excluded from all executable inputs and timing paths.

## Fixed mechanism and representation arms

The common classical executor `Q` is a deterministic event-state store: process parsed pickup, actor-movement and drop events in story order; maintain current actor/object locations and carrying state; answer the “where before” query by returning the object's last location before its first transition to the queried location. The exact semantics, edge cases, and an independent finite-state oracle must be implemented and audited on project-authored fixtures before any validation access. Q is frozen across arms.

| Group | Representation/training | Runtime path | Role |
|---|---|---|---|
| A | Frozen lexical event grammar and hand-coded verb/argument mapping | Raw text → lexical tuples → Q → answer | Classical surface representation |
| B | Frozen spaCy 3.8.0 dependency/lemma representation plus a committed deterministic role decoder | Raw text → spaCy → tuples → Q → answer | Modern representation with fixed Q |
| C | Character 3–5-gram linear event-role student distilled from B's train-only tuples | Raw text → compact student → tuples → Q → answer | H2 compact structured transfer |
| D | B full path, treated as the teacher reference for H2 | Same as B | Teacher system; not a distinct architecture from B |
| E | Character 3–5-gram event-role model trained directly on A's train-only pseudo-labels | Raw text → supervised role model → tuples → Q → answer | Directly learned light representation |
| F | One-hidden-layer MLP predicting the answer directly from raw story plus question; no support IDs | Raw text → MLP → answer | H3 lightweight neural baseline |
| G | Same compact direct answer model trained by distilling D's train-only answer distributions | Raw text → student MLP → answer | Direct distillation diagnostic |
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

Before fetching spaCy/model packages or reading validation, commit (1) source split hashes, (2) event grammar and Q semantics, (3) A–O runner and dependency lock, (4) independent verifier and fixtures, (5) exact CPU benchmark harness and (6) this plan. First run only the preregistered train mechanics/fit pipeline and validation once per frozen screen. Keep the test closed. A separate confirmatory plan is required before any test access. Overall research goal remains active regardless of R40 outcomes.
