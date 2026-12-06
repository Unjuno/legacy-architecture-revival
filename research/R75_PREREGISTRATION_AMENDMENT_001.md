# R75 preregistration amendment 001 — H1 scope, numeric gates, and environment

Registered 2026-12-06 before generating any R75 data or model outputs. This amendment fills the numeric and operational fields required by [R75 plan](R75_FAUSTUS_RELATION_STRUCTURE_TRANSFER.md) and binds the study to [source crosswalk](R75_SOURCE_IMPLEMENTATION_CROSSWALK.md). Status: **PREREGISTERED / PRE-DATA AUDIT REQUIRED**.

## H / T / D / C / U

- **H1:** On entirely held-out template lineages, B's frozen MiniLM representation and linear edge-role decoder will improve exact Concretion target accuracy over the frozen broad semantic cue parser A, with the same fixed marker engine and evaluator.
- **T:** Use five source primitives `I,D,S,C,F` and only the `Elaboration` + `Filler` → `Concretion` path pairing. Train on 10,000 statements (2,000/label) from 40 training-only template lineages (50/label/lineage); validation has 2,500 relation statements (500/label) from 20 held-out template lineages (25/label/lineage) and 1,000 graph queries over 100 story clusters; confirmation, if permitted, has 5,000 relation statements (1,000/label) from 20 new lineages (50/label/lineage) and 2,000 queries over 200 story clusters from disjoint entities. Counts and templates may be reduced only in a pre-data amendment supported by compute feasibility; they may not be increased/decreased after outputs are viewed. Three model seeds: 7511/7512/7513. Split by template semantic lineage and entity namespace. Each fact sentence includes direction; argument spans are predicted in the primary route. Oracle-span and O controls diagnose extraction versus the fixed engine.
- **D (development readiness):** Independent generator/oracle audit must pass 100% with zero row/label/path/collision mismatches; all declared strata nonempty; O must equal 100%; A must be between 50% and 99.5% answer accuracy; all B seeds must reach edge micro-F1 ≥0.90, macro-F1 ≥0.85, role/direction accuracy ≥0.90, query parsing ≥0.95, and target accuracy ≥0.90. F is a sparse relation-extraction control; report it without changing the H1 decision. If any gate fails, do not generate confirmation data.
- **D (H1 confirmation):** PASS if B mean exact target accuracy ≥90%, B−A ≥3 percentage points with paired 95% story-cluster bootstrap lower bound >0, edge macro-F1 ≥0.85, role/direction accuracy ≥0.90, query parse accuracy ≥0.95, O=100%, and independent audit PASS. FAIL if the paired interval upper bound ≤0 or B misses the 90% absolute floor; otherwise UNCERTAIN. If A≥99.5%, H1 is `NOT_INFORMATIVE_CEILING`.
- **D (H2):** `NOT_RUN`. R75 has no teacher-to-compact-runtime transfer and no H2 decision.
- **D (H3):** `NOT_RUN`. R75 has no direct-answer MLP/BFS mechanism comparison and no H3 decision.
- **C:** MiniLM has broad language pretraining; templates may still expose semantic labels. A is finite and authored. Edge-annotation and engine-oracle semantics can share assumptions. A correct marker answer may be easier than relation extraction; MLP can learn the generated query shortcuts. R19 provides related failure analysis but not R75 training examples.
- **U:** Synthetic, project-authored English only; one source-informed partial FAUSTUS fragment, one target collision class, single pretrained model family, no human-annotated natural text, no historical causation claim. Pretraining overlap unknown. Energy not measured unless a meter is present.

## Representation and comparison details

- **A:** Deterministic semantic cue/argument-role parser frozen from primary source and the train template manifest. It must identify relation and ordered source/target entity spans from raw sentences. It may use bounded lexical/grammatical patterns and abstain on unsupported forms; coverage and abstention count as errors. Freeze before validation generation. A is intended as a competent grammar-level parser, not an oracle and not an intentionally crippled cue list.
- **B:** `sentence-transformers/all-MiniLM-L6-v2`, immutable revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`, quantized ONNX AVX2 encoder, Apache-2.0 model-card declaration. Assets are external and must match [model manifest](../experiments/r18_minilm_h1/model_manifest_v1.json): ONNX SHA-256 `b941bf19f1f1283680f449fa6a7336bb5600bdcd5f84d10ddc5cd72218a0fd21`, tokenizer SHA-256 `be50c3628f2bf5bb5e3a7f17b1f74611b2561a3a27eeab05e5aa30f411572037`. Three logistic heads, seed set above, fixed C grid `{0.1,1,10}`, choose by 5-fold group cross-validation across training template lineages only using macro-F1; tie → smaller C. No prompt/API/fine-tuning.
- **F:** Word/character TF-IDF plus logistic relation/role extraction, same rows and split, three seeds, same 5-fold group cross-validation/C grid. This is a descriptive extraction control and is not an H3 direct-answer baseline.
- **O:** Gold edge labels, source/target spans and gold query parse into the fixed marker engine; diagnostic only.

## Statistical protocol and cost boundary

- Primary unit is story cluster. Pair every route on the same query; use 10,000 cluster bootstrap replicates, PCG64 seed `7501`, percentile two-sided 95% interval. For H1, average the three B seeds within query before cluster resampling; also report all seed-specific estimates. No query-only bootstrap.
- CPU, batch size 1, one thread (`OMP_NUM_THREADS=1`, `OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, `NUMEXPR_NUM_THREADS=1`), ONNX Runtime CPU provider and float32/INT8 model as pinned. Record actual CPU model, governor if readable, OS, Python, package lock, backend, hardware, wall and process CPU times.
- End-to-end timed H1 path: raw story and question → tokenization/encoding → relation and argument extraction → graph materialization → marker inference → answer formatting. Report encoder/extraction, graph build, and mechanism separately; no efficiency claim is preregistered. Record startup wall time, p50/p95 query latency, throughput, model/artifact bytes and isolated peak RSS. Energy is `NOT_MEASURED` absent a calibrated meter.
- Report offline pretraining as unavailable and local feature extraction and fitting costs separately. No amortized deployment claim.

## Environment and rights freeze

No third-party text is used. R75 templates and generated rows are project-authored and will be marked CC0-1.0. Do not commit pretrained weights. The local R64 ONNX/tokenizer bytes match the registered R19/R64 hashes; re-hash all required model files before any R75 generation and check immutable metadata. The installed R19/R64 environment used Python 3.12.14, NumPy 2.3.5, scikit-learn 1.8.0, ONNX Runtime 1.32.0, and tokenizers 0.23.3; generate a complete isolated `--require-hashes` lock and record OS/CPU before freezing. No paid API or external compute.

## Frozen split-generation and audit order

1. Commit the source crosswalk, semantic template registry, overlap-audit code, independent symbolic oracle, fixtures, model/dependency lock, generator, runner, verifier, and this amendment.
2. Run only design-time fixtures and metadata/hash checks. They must not generate train/dev/confirmation instances or fit a model.
3. Generate train rows and a separate validation candidate only after independent audit code/hash is committed. Confirmation rows do not exist at this stage.
4. Fit and score once on train/validation. Preserve all failures. If any D gate fails, mark `NOT_RUN_CONFIRMATION` and select a fresh candidate or redesign under a new preregistration; do not tune the viewed validation.
5. If all gates pass, commit a validation gate file binding validation data, source, code, weights, lock, thresholds and independent audit. Only then generate fresh confirmation entities/lineages, checksum and commit them before one-time scoring.
6. Independent verifier executes in a fresh process/environment, replays all route predictions and costs from committed rows, recomputes exact CIs and status, and checks every hash. Any source/code mismatch or missing raw output sets overall archive status FAIL; exploratory numbers do not become a PASS.

The R75 overall study status can only be `PASS`, `FAIL`, `UNCERTAIN`, or `NOT_RUN`; H1/H2/H3 each receive their own status. This amendment is not authority to generate confirmation data before every listed implementation artifact and lock has been committed.
