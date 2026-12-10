# R27 slot-annotated structure parsing screen

Status: **protocol frozen before fit; H3 now FAIL for this narrow implementation/task screen**. The result does not count as full semantic parsing or complete the overall research goal. Do not pool with raw-NL screen.

## Data interpretation and task boundary

The pinned source-column audit establishes that:

- `nl_gold_linked` prefixes lines `[Class] = entity-value` before the NL question.
- `entities` contains exact `xN.Class.property:value = surface-form` mappings.
- `nl_bracketed` inserts `[xN.Class.property:value]` slot annotations inline in the NL.

The independent Cypher parser audit finds 4,099 distinct equality slots (4,140 condition occurrences including 41 duplicates); both `entities` and inline `nl_bracketed` exactly encode the distinct slot set in all 2,905 train rows. The project will therefore use **only** `nl_bracketed` as input. This supplies oracle entity linking and typed predicate/value slots. Predicting the value-stripped AST skeleton tests remaining query-structure composition under given slots. It does not test raw entity linking or end-to-end semantic parsing.

Primary source: Cazzaro et al. (2025), “ZOGRASCOPE: A New Benchmark for Semantic Parsing over Property Graphs,” Findings EMNLP 2025, DOI 10.18653/v1/2025.findings-emnlp.227; official README defines `nl_bracketed` as replacing entity text and `entities` as entity mappings. Pole graph reuse terms remain unresolved; no query execution or graph accuracy is permitted.

## H/T/D/C/U

### H1: modern representation on fixed mechanism

- **H:** With the input condition, output skeleton inventory, folds, and one-state-per-skeleton weighted acceptor/readout held fixed, frozen DistilBERT `[CLS]` features improve over hashed lexical n-gram features on `nl_bracketed`.
- **T:** Three seeds 17/23/29; same exact-query-group folds; same linear log-loss readout; BERT revision `12040accade4e8a0f71eabdb258fecc2e7e948be`, fp32 CPU, max length 128. Report micro/macro exact skeleton accuracy and paired query-group bootstrap CIs. Include full tokenization+encoder cost because the encoder sees evaluation inputs.
- **D:** H1 screen PASS only if mean B−A ≥3.0 pp and each pooled-seed query-group bootstrap 95% lower bound >0; otherwise candidate-specific FAIL. Exploratory only; source training member was previously inspected.
- **C:** Slot markup may dominate model signal; this condition differs materially from raw NL. Frozen CLS may be unsuitable for 444-class supervision. No historical cause follows.
- **U:** Gold slots and within-label folds limit composition. No official test or graph data; no H2/H3 inferred.

### H3: WFA versus simple lightweight neural model

- **H:** A one-state-per-class weighted acceptor over hashed word unigram/bigram/character features has a better quality/resource tradeoff than a small non-attention MLP on identical inputs and labels.
- **T:** A fixed sparse linear per-class score table (WFA-compatible weighted loops; tokenizer/feature hash and renderer included) versus one-hidden-layer MLP width 128, max 150 epochs with early stopping (patience 12), same 65,536-dimensional hashed input, folds, seeds and single-thread CPU. Log convergence status. Use batch-one full path plus batch throughput; isolate fresh-process RSS and serialized artifact bytes.
- **D:** WFA H3 screen PASS only if its exact accuracy is within 1 pp of an adequately converged MLP (paired query-group bootstrap lower bound >−1 pp), at least 2× faster end-to-end and no larger in bytes or isolated RSS. If MLP macro accuracy <50% or fails to converge on any seed, H3=NOT_RUN/UNCERTAIN, not a classical win.
- **C:** MLP capacity/optimization and feature-backend implementation can dominate; WFA linear scores are closely related to multinomial linear models, so the result only applies to this finite classifier implementation.
- **U:** Oracle-conditioned skeleton classification only; does not measure raw-NL parsing, entity linking, graph execution, unbounded Cypher, energy or unseen official compositional behavior.

### H2

H2 is **NOT_RUN** in this cycle. It requires a separate attention-free student that reproduces a competent teacher and full new-input quality while including all feature extraction and decoding. H1 does not imply H2.

## Fold and archive protocol

Use only the pinned official train CSV (SHA-256 `b889c4b6866d0750b89bde4ef13a20cd920cb7da4ba83262106d43a38c62b77d`; Git blob `f126b8ad663ca81c37547650efad99247a4288ce`) with newline-safe CSV parsing. Split within each full value-stripped AST skeleton by exact raw `mr` query groups, hold one deterministic group per eligible label, keep duplicate input strings indivisible, and retain at least one training member per validation label. Single-query labels remain training-only. Freeze fold IDs/hashes before model fitting; raw examples and embeddings are never archived.

Pin every code/model/dependency hash. Set torch and native CPU thread count to one. Log CPU model, OS, Python/library/backend, dtype, batch size, warmup/repetition policy, clock information where available and energy as NOT_MEASURED if unavailable. Use fresh child processes for per-method peak RSS. Archive prediction label IDs/hashes, run configs, raw aggregate metrics and independent audit. Keep all official evaluation files closed.

## Candidate decision

This task variant can evaluate H1 and H3 separately under an explicit gold-slot condition. It cannot support the project's final success criteria or establish a deployable full parser by itself. If the result does not qualify, move to another historical mechanism and continue the overall program; do not call the overall goal complete.


## Outcome (appended after the frozen protocol)

The three-seed H3 screen failed its registered noninferiority and speed gates. The paired WFA−MLP exact accuracy difference is −1.56 pp (query-group bootstrap 95% CI −3.03 to −0.10); the WFA-compatible linear readout is about 160–178× slower end-to-end in the recorded CPU path and has 232.8 MB of inference parameters vs 67.6 MB for MLP. The independent audit passes all fold and prediction checks. Audit correction history is in the [result archive](../results/zograscope_slot_structure_h3_20261205_r1/README.md); the authoritative audit fixes an initial speed-ratio direction error and bootstrap statistic mismatch. H1 and H2 are NOT_RUN; no historical cause is established. Do not retune these folds and claim confirmation. Continue with a distinct fresh-task mechanism comparison.


## H1 contextual representation outcome (separate experiment)

Frozen DistilBERT `[CLS]` on the same oracle-slot inputs fails its separately registered H1 threshold: mean B−A micro accuracy −51.67 pp; all three query-group bootstrap 95% intervals are below zero. Independent audit passes. Contextual extraction and input latency are recorded, but this model still contains attention and H2 is NOT_RUN. This does not alter the separate H3 FAIL or establish a general representation limitation. Validation is viewed and must not be reused for confirmatory tuning. See [H1 plan](R27_SLOT_ANNOTATED_H1_PLAN.md) and [result](../results/zograscope_slot_contextual_h1_20261205_r1/README.md).
