# R63 development H1 and readiness preregistration

Registered: 2026-12-05, before any development corpus is generated or scored. Status: **FROZEN FOR DEVELOPMENT GENERATION** after this change is committed. This authorizes only development data generation and H1/readiness evaluation. Confirmation data remain closed.

## Question and claim boundary

Test H1 for this controlled task: with the same fixed one-step typed relation-composition executor, do frozen MiniLM sentence features and train-fitted linear heads improve exact relation-and-direction extraction over a frozen cue parser? Also compare a train-fitted sparse lexical model and a gold-structure diagnostic. This does not test H2, H3, a general architecture-family advantage, open-domain semantics, or historical causation.

## Data boundary and design

- Training source: only `results/r63_train_feasibility_20261205_r5/train.jsonl`; SHA-256 `056f0981de9c74792155abf47020761015b8acf2e9109a97c41c697adfcbd777`.
- Development: generate exactly 4,800 graph clusters, seed `6304`, independent from the approved train seed `6306`. No confirmation output is written.
- Templates: development lineage IDs 8–11 only for fact, rule, and query surfaces. Train lineage IDs 0–7 may not occur. Confirmation IDs 12–15 remain unused. Fact, rule, and query template IDs are assigned independently of each other and of rule schema.
- Factorial cells: each of the 24 ordered schemas × 2 path orientations has exactly 100 clusters. Each row has eight facts and paired TRUE/UNKNOWN questions. Target: 38,400 fact sentences, 4,800 TRUE and 4,800 UNKNOWN queries.
- Entities and graph RNG derive only from the development seed namespace. No train examples, entity IDs, or graph IDs are reused.
- The current manifest/generator are frozen for this development build. Any semantic or generator correction requires a new version, new seed, and replacement preregistration before scoring.

## Systems frozen before scoring

1. **A — train-only cue parser:** use only train facts to create a relation-cue dictionary. Replace exact entity IDs by `ENT`, lowercase, retain alphabetic tokens, and lemmatize in this order: if token length >4 and suffix is `ies`, replace it with `y`; else if length >5 and suffix is `ing`, remove `ing`; else if length >4 and suffix is `ed`, remove `ed`; else if length >3 and terminal `s`, remove `s`; otherwise leave it unchanged. Exclude a fixed stopword list (`a, an, the, in, on, at, of, for, as, by, to, from, and, or, is, are, was, were, be, been, being, this, that, it, its, with, within, according, record, records, table, data, entry, entries, relation, event, item, object, unit, artifact, result, output, source, ent`). Map a remaining cue to the relation with the greatest train-template occurrence count; discard ties. At inference, choose the relation with the greatest summed cue count; ties or no cues abstain and count wrong. Direction is the first/second entity order rule induced from training text by comparing exact source and target mention offsets, using majority vote; ties abstain. No development text may alter either dictionary.
2. **F — sparse supervised baseline:** word and character TF-IDF features over the sentence after replacing the two entity strings, in order of mention, with `[E1]`/`[E2]`; train one multinomial logistic regression for the four relations and one binary logistic regression for whether source is the first mentioned entity. Fixed settings: word analyzer 1–2 grams, character analyzer `char` 2–5 grams, concatenate then L2-normalize the feature vectors, `C=1.0`, `max_iter=2000`, `class_weight=None`, `solver=lbfgs`, seeds 11/23/37.
3. **B — contextual representation:** cached local `all-MiniLM-L6-v2` CPU ONNX asset, revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`, quantized AVX2 asset SHA-256 `b941bf19f1f1283680f449fa6a7336bb5600bdcd5f84d10ddc5cd72218a0fd21`, tokenizer SHA-256 `be50c3628f2bf5bb5e3a7f17b1f74611b2561a3a27eeab05e5aa30f411572037`. Replace the two entity strings in order of mention with `[E1]`/`[E2]`; tokenize with the pinned tokenizer, truncate at 128 tokens, and use attention-mask mean-pooled final hidden states. Train labels use exact text offsets to mark whether the gold source is first or second. Fit separate L2 logistic heads for relation and source-first orientation. Fixed `C=1.0`, `max_iter=2000`, `solver=lbfgs`, seeds 11/23/37. Encoder frozen, no fine-tuning, no external service.
4. **O — diagnostic:** gold relations and ordered endpoints supplied to the same executor; this is not a practical system or representation.

A and F are implementation baselines for this registered task. If the frozen A implementation is defective, preserve its result and report the defect; do not repair it after viewing development outcomes. Any correction requires a new preregistration and fresh development generation.

## Parsing and execution boundary

Fact input is the complete fact sentence with exactly two known entity IDs. Each system must return relation and source-first/source-second orientation. Entity surface extraction uses a shared exact-ID matcher; its cost is included in serving-path time. The query and rule parsers are shared deterministic parsers over the explicit relation labels and ordered entity IDs in their controlled templates; their errors and costs are separately recorded and included. Every predicted edge is passed to the same one-step join executor that applies the single listed rule to the predicted fact graph. Exact query answers, edge exact-match, relation macro-F1, orientation accuracy, and query/rule parse accuracy are reported.

## Training and evaluation procedure

- Fit each learned head with three fixed seeds: 11, 23, and 37. No hyperparameter selection on development data.
- Development is scored once after generator/verifier audit passes. Grouping unit for all uncertainty estimates is graph cluster; paired system differences use identical clusters.
- Report per-seed metrics, equal-weight mean across seeds, and 10,000-resample paired graph-cluster bootstrap 95% percentile intervals for B−A final-answer accuracy. Bootstrap RNG seed is `64311`; resample 4,800 graph-cluster indices with replacement and use the same sampled indices for paired systems and queries. Also report intervals for B−F and B−O, without changing the primary comparison.
- Do not filter examples after scoring. If pre-score integrity audit fails, archive the failed development build and stop model scoring; fix only in a new version/seed/preregistration.

## Frozen gates

- **Development data gate:** exactly 4,800 rows; 100 per schema-orientation cell; zero train template IDs; all eight approved train IDs used and excluded from dev; all four development IDs used for every template family; both labels 4,800 each; independent full-row renderer/closure verification; zero errors; required relation × role × direction counts reported.
- **Model readiness:** O must be 100% exact. A must be below 90% exact answer accuracy; otherwise H1 is `NOT_RUN` because the registered room-for-improvement gate is not met. Any learned comparator below 90% mean answer accuracy is inadequate for a later H2/H3 plan.
- **H1 PASS:** B−A ≥3 percentage points, primary paired cluster-bootstrap 95% lower bound >0, B edge macro-F1 ≥0.85 and B answer accuracy ≥0.90, with O=100%. Edge macro-F1 is macro-F1 over eight gold joint labels (4 relations × 2 source-mention orders); abstentions are wrong predictions against those eight fixed labels.
- **H1 FAIL:** if adequate O=100%, but B−A is <3 pp, its interval is wholly ≤0, or B misses the registered edge/answer floor. Otherwise `UNCERTAIN`. A readiness miss is `NOT_RUN`, not H1 failure.
- There is no H2/H3 or confirmation criterion in this phase. They require separate pre-data preregistrations after reviewing development results.

## Runtime and environment reporting

The development set is not a speed confirmation. Record feature extraction, classification, graph construction, query/rule parsing, execution, and decode as separate components and as complete raw-text-to-answer path. For descriptive batch-one serving timing, use the first 200 development clusters in file order, unchanged across systems; report p50/p95 latency, throughput, model/artifact bytes, process peak RSS, backend/software versions, CPU model/governor and numeric precision. Use CPU only, at most three threads/process. Distinguish offline corpus encoding/training from serving. Energy is `NOT_MEASURED` absent a physical meter. Do not claim speedup from framework comparison in this H1 phase.

## Controls and limitations

- The semantics are stipulated by a generated formal task, including odd cross-relation composition axioms.
- MiniLM pretraining overlap with common vocabulary is unknown; no benchmark examples are sourced externally.
- Four held-out template IDs per family provide limited paraphrase diversity and do not establish broad language generalization.
- A's lexical dictionary is intentionally a simple classical extraction control; its result is task-specific.
- Independent human review agreement is unavailable; retain that limitation.
- Preserve all generated data, raw predictions, model artifacts/configuration, environment, hashes, analysis code and failures in a new immutable `results/r63_development_h1_20261205_r1/` archive.

## Implementation addendum 001 (2026-12-05, before model scoring)

The development corpus had passed its independent integrity audit but no predictions had been computed when these implementation details were frozen. Training labels for source mention order come from exact source/target string offsets in fact text, not from the graph path-orientation tag. All systems use the same exact-ID fact mention matcher and the same template-grammar rule/query parsers; parser exact-match rates are reported. The typed executor performs one relational join of the predicted body1 and body2 edges and tests parsed queries against the resulting head edges. O receives the gold edges and the same parsed rule/query inputs. The MiniLM embedding is the raw attention-mask mean of final token states (no embedding normalization); tokenizer truncation is 128 tokens and offline encoding batch size is 32. ONNX Runtime uses CPUExecutionProvider, intra-op threads 3, inter-op threads 1, sequential mode. Descriptive end-to-end timing processes each of the first 200 clusters fact-by-fact at batch size 1. All other thresholds and seeds remain as above.


## Implementation addendum 002 (2026-12-05, before model scoring)

The cue parser lemmatization implementation follows the token-length thresholds and rule ordering stated in system A exactly. Model fitting captures and archives all scikit-learn warnings per model/seed, including convergence warnings. The development corpus remains unchanged; no predictions had been produced at this amendment.

## Implementation addendum 003 (2026-12-05, after pre-fit launcher failure)

Run attempt 001 aborted before feature encoding/model fit because of an uninitialized artifact-list variable; no predictions or metrics were produced. Preserve the partial artifact and error in `results/r63_development_h1_20261205_r1/run_001/`. The correction only moves list initialization before artifact recording. No data, feature choices, model settings, thresholds or seeds changed. The corrected execution must use a new output directory.

## Implementation addendum 004 (2026-12-05, before run 003 scoring)

Run 002 was interrupted after approximately 17 minutes in offline MiniLM ONNX encoding with batch size 32; no scores or model fits were produced. Its partial cue-parser artifact and interruption record are preserved in `results/r63_development_h1_20261205_r1/run_002/`. The frozen protocol's fact set is 134,400 train-plus-development sentences; the batch-32 loop caused 4,200 serial ONNX invocations and did not complete within the available execution window. To make the already registered evaluation executable, run 003 changes only offline embedding batch size from 32 to 128. The model asset, tokenizer, truncation, pooling, examples, train/dev boundary, feature semantics, three seeds, heads, thresholds, bootstrap, and all analysis remain fixed. The larger batch changes computational scheduling only; numerical outputs are recomputed from scratch and no run-002 partial embedding or output is reused. Batch-one descriptive serving timing is unchanged. Any OOM/unsupported-shape error will be preserved as another unsuccessful run; no thresholds or data will be revised.

## Implementation addendum 005 (2026-12-05, before run 004 scoring)

Run 003 was interrupted during offline embedding after about 3 minutes; no scores were produced. Audit of the preregistered normalized text inputs found exactly 32 unique training strings among 96,000 facts and 16 unique development strings among 38,400 facts. These are controlled template sentences after the already frozen entity normalization. Run 004 will memoize the frozen deterministic MiniLM embedding by exact normalized sentence string, compute each distinct string once, and map its bit-identical embedding back to all corresponding rows. This is mathematically equivalent to independently evaluating the same frozen model on duplicate strings and changes neither examples nor model/features/labels/training weights/metrics/seeds/gates. The total row multiplicities are preserved when fitting heads and evaluating. Batch size remains 128. No partial work from runs 002 or 003 is reused. The cache applies to this offline corpus computation only; measured batch-one serving remains uncached and includes the original full runtime path. Run 003's interruption and partial artifact remain preserved.

## Analysis correction 001 (2026-12-05)

Independent replay attempt 001 stopped before any calculation because the verifier referenced `defaultdict` without importing it. The traceback and attempt status are recorded at `results/r63_development_h1_20261205_r1/run_004/independent_verification_attempt_001.txt`. The verifier fix adds only the missing standard-library import; it does not change scoring, predictions, metrics, thresholds, or the H1 rule. Replay attempt 002 uses a fresh report path and must pass before the run is treated as independently verified.

Verifier correction 002: independent replay attempt 002 reached outcome aggregation but stopped because cluster result mappings used nested defaultdict values with tuple keys. The verifier now uses simple list-valued mappings consistent with its `(method, seed)` keys. No evaluation logic changed. The failed attempt is recorded alongside attempt 001, and a new replay is required.

## Runtime correction 001 (2026-12-05, before run 005)

Run 004 score replay passed independently (`H1=FAIL`, zero mismatches), but optional descriptive timing failed because the timing helper unpacked the two-value `mark_entities` return into three variables. Run 005 corrects this local unpacking error and reruns the same frozen evaluation unchanged to obtain the preregistered descriptive first-200-cluster timing. Run 004 predictions, metrics, score, and failed timing status remain preserved. This correction changes no model, data, threshold, or inference logic; no speed claim is authorized from the development timing.

## Runtime correction 002 (2026-12-05, before run 006)

Run 005 corrected the entity unpacking error and independently reproduced the run-004 metrics with zero replay mismatches, but descriptive timing stopped on `KeyError('wv')`: dispatch passed the combined timing-model map rather than the selected method's component dictionary. Run 006 passes only `timing_models[sys_name]` to the timer. This does not affect scoring or model fitting; the correction exists solely to complete the preregistered development timing. Runs 004 and 005 remain preserved.
