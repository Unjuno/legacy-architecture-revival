# R104: ordered-mention representations for text-to-graph H1

**Registered:** 2026-12-08 UTC, before R104 manifest construction, data generation, model fitting, or evaluation.  
**Status:** `PREREGISTERED_DESIGN_ONLY`; no R104 text, rows, models, or scores exist.  
**Parent evidence:** R63 H1, independently replayed; its development and confirmation splits remain closed and will not be reused.

## Purpose and boundaries

R63's independent H1 replay found MiniLM relation accuracy of 100% but direction accuracy of 43.568%, below the exact-cue baseline's 50.013%; answer accuracy was 58.375% for MiniLM, 62.198% for A, and 67.927% for the sparse lexical F. The result is an observed error pattern, not evidence that mean pooling caused the error. R104 tests whether a role-aware representation built from the two surface-ordered entity mentions preserves relation direction better than sentence mean pooling on a fresh synthetic task.

R104 tests **H1 only**: improve a learned text-to-directed-edge representation while the downstream one-step graph executor remains fixed. It does not test H2 compilation, H3 executor superiority, open-domain language understanding, or historical failure causes. A positive result is evidence only for this generated task family. The source/target gold roles are labels, never encoder inputs; the representation sees only the raw sentence and the two exact entity strings already supplied as task input.

## Frozen task/data design

- Author a wholly new CC0 project-generated manifest: four stipulated binary relation types (`contains`, `precedes`, `assigned_to`, `derived_from`), 16 fact surface templates per relation, 16 rule templates, and 16 query templates. Copy no R18/R19/R63 surface sentence, template text, generated record, or data artifact; the relation names, stipulated semantics, and one-step executor are intentionally held constant with R63 to make this a controlled new H1 variant. Record exact normalized and token-level overlap audits before generation. A generator implementation may use the new frozen manifest only.
- **Pre-generation overlap gate:** NFC-normalize and lowercase each template; replace `{a}`, `{b}`, `{p}`, `{p1}`, `{p2}`, `{p3}` with typed placeholders; collapse whitespace. Require zero exact normalized duplicates against the full R18/R19/R63 template inventories and within R104. Tokenize normalized templates as lowercase alphanumeric tokens after placeholder replacement; compute set Jaccard for every pair within R104 and across each R104-vs-R18/R19/R63 inventory. Record maximums and all pairs ≥0.85. Any pair ≥0.85 pauses data generation for a separately logged manual source/near-duplicate review and, if wording changes, a new manifest hash/amendment. Token overlap below that fixed threshold is descriptive and reported; it is not silently tuned after generation.
- Use 16 template lineages per family: IDs 0–7 for fit, 8–11 for development, and 12–15 for confirmation. No lineage, exact template, cluster/entity ID, or generator RNG state crosses splits. All families are crossed independently with rule schema and direction.
- Use 12,000 fit clusters, 4,800 development clusters, and 4,800 confirmation clusters. Cross the 24 ordered rule schemas with two path orientations: 250 fit, 100 development, and 100 confirmation clusters per schema×orientation cell. Each cluster contains eight fact sentences, one explicitly stipulated two-premise composition rule, and paired TRUE/UNKNOWN queries. TRUE means one derivation under the listed rule; UNKNOWN means no derivation under the finite open-world task. This does not claim real-world entailment.
- Use fresh `r104`-namespaced opaque entity IDs. Derive each split's graph RNG only from `SHA256("LRAR-R104-v1|<split>|<seed>|<cluster>")`, with fixed, distinct split seeds to be written into the manifest before generation. Fit seeds for learned heads are `{17, 29, 43}`. No source text or rows from earlier R63 attempts may be used to tune or select R104 templates.
- Before model scoring, generate fit only and independently verify every rendered sentence, relation/direction label, rule, graph closure, query answer, cell count, split/template disjointness, and unique entity namespace. If any check fails, preserve the failed attempt and revise only under a new version and preregistration. After fit-only gates pass, freeze code/settings/hashes before generating development. Generate confirmation only after the development gate and a second committed freeze; keep confirmation answers unavailable until the one-time score.

## Systems and representation controls

All systems receive each fact's raw sentence and its two exact entity strings (for entity matching only); all produce a relation and whether the source is the first or second mentioned entity. `source_first` is computed from gold labels for training/scoring and is not fed to any encoder or feature builder.

1. **A — train-only cue parser:** reproduce the R63 algorithm exactly (train-template lexical cues, fixed lemmatization/stopword rules, majority source-mention order); no dev-derived cue. It is an explicit baseline, not a claim of grammar completeness.
2. **F — sparse lexical baseline:** reproduce R63 word unigram/bigram and character 2–5 gram TF-IDF logistic heads on input with entities replaced by `[E1]`/`[E2]`, fixed `C=1`, `max_iter=2000`, `lbfgs`, and three registered fit seeds.
3. **B-mean — contextual control:** pinned local `all-MiniLM-L6-v2` quantized AVX2 ONNX asset, revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`, same R63 tokenizer and same surface-order `[E1]`/`[E2]` substitution; use attention-mask mean pooling of final token states and separate L2 logistic relation and source-first heads (`C=1`, `max_iter=2000`, `lbfgs`, seeds 17/29/43). The observed model/tokenizer hashes are recorded in the implementation freeze and checked before use.
4. **B-pair — role-aware contextual representation:** run the exact same frozen ONNX model over the same marked sentence. Use tokenizer offsets to pool final hidden states overlapping the `[E1]` and `[E2]` marker spans, without consulting gold direction. Form one fixed feature vector by concatenating the global attention-mask mean, pooled E1 vector, pooled E2 vector, and ordered difference `(E1−E2)`. Fit the same separate logistic heads/settings/seeds as B-mean. No fine-tuning or new pretrained resource. If a marker is absent, truncated, or maps to no token, count it as an invalid representation and wrong prediction; do not silently fall back to B-mean.
5. **O — oracle ceiling:** gold edges and query/rule inputs through the same independent one-step executor. Diagnostic only; not a practical system.

The B-pair representation uses mention order derived solely from text offsets and the two supplied strings. It must never mark a mention with its gold source/target role. The independent verifier must reconstruct marker spans from raw text and reproduce the pooling indices independently of the training helper.

## Hypotheses and decision rules

### H1a: representation improvement

- **H:** B-pair improves final exact TRUE/UNKNOWN query-pair accuracy over A on unseen R104 template lineages while using the identical graph/rule/query executor.
- **T:** Fit A/F/B-mean/B-pair on fit clusters; development adequacy screen; after code and hashes are frozen, score confirmation once. Report per-seed relation, mention-order direction, joint directed-edge macro-F1, rule/query parser accuracy, and final answer accuracy. Compare paired predictions by cluster.
- **D:** Development readiness requires O=100%, A mean answer accuracy <90%, B-pair mean answer accuracy ≥95%, and no B-pair seed below 90%. Otherwise H1a is `NOT_RUN_INADEQUATE_ORACLE_OR_BASELINE`, and confirmation remains closed. On confirmation, `PASS_H1A` requires B-pair answer accuracy ≥90%, eight-way joint edge macro-F1 ≥0.85, mean B-pair−A answer accuracy ≥3 percentage points with paired 95% cluster-bootstrap lower bound >0, and B-pair noninferior to the stronger of A/F within a 1 pp margin. In each bootstrap replicate, compute `B-pair − max(A,F)` from paired cluster resamples and require its 95% lower bound ≥−1 pp. Report B-pair−F even if H1a fails. `FAIL_H1A` if an adequate run decisively misses any registered condition; otherwise `UNCERTAIN`. Do not tune after development.
- **C:** A may be weak; sparse F may be stronger; stipulated text may encode direction cues; supplied entity strings simplify entity recognition; template families remain finite; MiniLM pretraining exposure is unknown.
- **U:** One generated task and one CPU/software stack; no real corpus, naturalness adjudication, open-domain semantics, or historical-cause evidence.

### H1b: ordered mention pooling diagnostic (secondary; distinct from H1a)

- **H:** B-pair improves source-mention-order direction accuracy over B-mean on the same examples because its fixed representation retains ordered local contextual states.
- **T:** Use paired cluster predictions and the same three seeds, with no model selection or changes based on this secondary contrast.
- **D:** Report PASS/FAIL/UNCERTAIN for the diagnostic using a ≥5 percentage-point mean direction-accuracy gain and a paired 95% cluster-bootstrap lower bound >0. This diagnostic does not itself pass H1a and makes no causal claim about why R63 failed.
- **C:** Additional feature dimensions, representation capacity, or optimizer behavior may explain any gain; a direction gain may not yield query-answer benefit.
- **U:** This is a within-encoder feature ablation on a generated task, not a comparison of model families.

## Statistics, runtime, and compute

- Use three predeclared fit seeds `{17,29,43}`. Primary point estimate is the equal-weight mean over seed-specific paired cluster outcomes. Bootstrap graph clusters with replacement, pairing systems on the same sampled clusters; 20,000 resamples, PCG64 seed `20261208`. Report all per-seed metrics and 95% percentile intervals.
- Confirmation metrics: exact query-pair accuracy; eight-class joint relation×direction macro-F1; relation macro-F1; direction accuracy; invalid/abstained extraction rate; and each schema/orientation/template-lineage stratum. O must score 100% before model outcomes are interpreted.
- Report full raw-text-to-answer costs for A/F/B-mean/B-pair: entity string matching/offsets, tokenization, encoder, pooling, head prediction, rule/query parsing, graph construction, execution, and answer decode. Report model/artifact bytes, cold initialization, per-cluster latency distribution, throughput, process peak RSS, CPU model/affinity/governor, library versions, numerical precision, backend, thread count, and batch size. Offline encoding/training is reported separately and is not omitted from lifecycle accounting. Energy is `NOT_MEASURED` without a physical meter. This is not an H2 speed claim; the transformer remains in the runtime path.
- CPU only; max three threads per process; no paid APIs or external compute. Fixed budget: 21,600 process CPU-seconds total for generation/audits/fitting/scoring and 12 GiB peak RSS. Stop and archive on exhaustion; do not shrink the registered model, seeds, or evaluation post hoc. Pre-data profiling may motivate a new amendment only before scoring/generation of the affected split.

## Preservation and next action

Preserve all generator versions, failed attempts, fit/dev/confirmation files, manifests, predictions, checkpoints, timings, independent verifier output, source/model hashes, and environment metadata under a fresh `results/r104_role_aware_pooling_h1_<date>_r1/`; never overwrite R63 or prior R104 attempts. Generated artifacts may be CC0; do not commit any pretrained model binary. Update README, STATUS, and AGENDA at every gate. First implement and independently audit the new manifest/generator and offset-pooling mechanics; no R104 data or model execution is authorized by this design until that source freeze is committed.

## Evidence references

- R63 H1 preregistration: [R63_DEVELOPMENT_H1_PREREGISTRATION.md](R63_DEVELOPMENT_H1_PREREGISTRATION.md).
- R63 independent result and directional diagnostic: [attempt report](../results/r63_development_h1_20261205_r1/run_006/README.md), [direction-error analysis](../results/r63_development_h1_20261205_r1/analysis/direction_error_strata.json).
- The pinned MiniLM model and tokenizer are locally present at preflight, with hashes `b941bf19f1f1283680f449fa6a7336bb5600bdcd5f84d10ddc5cd72218a0fd21` and `be50c3628f2bf5bb5e3a7f17b1f74611b2561a3a27eeab05e5aa30f411572037`, respectively. Exact version/license provenance remains as recorded by R63; recheck license/source before use.
