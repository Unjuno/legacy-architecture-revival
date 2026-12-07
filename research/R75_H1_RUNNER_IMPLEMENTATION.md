# R75 H1 runner implementation and readiness audit

Date: 2026-12-06. R75 remains **NOT_RUN**. No R75 corpus rows, fitted heads, or scored outputs were created during this implementation cycle.

## H / T / D / C / U

- **H (registered):** with the FAUSTUS-style marker mechanism and query evaluator fixed, the frozen MiniLM text representation and linear edge/role decoders (B) improve held-out-lineage candidate-collision target accuracy over the frozen source-derived Parser A. This is the narrow synthetic R75 H1 claim; it does not establish that representation limits caused a historical failure.
- **T:** run only after the reviewed registry passes its freeze gate and the generated archive passes the independent corpus audit. The runner trains on development train lineages, evaluates the registered validation or confirmation split, and uses the same marker executor/query parser across routes. Routes are A (Parser A v2), B (MiniLM embeddings plus three linear heads for label/source/target), F (word/character TF-IDF plus the same heads), and O (gold-structure executor diagnostic). B seeds are 7511, 7512, and 7513. Model selection uses five-fold GroupKFold over training lineages and C in {0.1, 1, 10}; F is descriptive and is not substituted into the H1 decision.
- **D:** the runner implements the thresholds registered in Amendment 001 and retains separate development-gate and confirmation statuses. `PASS_DEVELOPMENT_GATE` is not an H1 PASS. Confirmation H1 PASS also requires B−A ≥3 points and the paired story-cluster 95% bootstrap lower bound >0; the ceiling, absolute-score, macro-F1, direction, query-parse, and O criteria are applied as registered. R75 has no runtime speed PASS criterion; timing and capacity are measured descriptively.
- **C:** authored templates may expose lexical cues, parser A may be unusually well matched to the synthetic grammar, and the 8 held-out lineages can yield lineage-sensitive results. The train-only lexical and parser screens already make this concern concrete; they do not measure validation performance.
- **U:** the study is project-authored synthetic data and only tests text-to-edge construction plus one fixed path-collision query. It does not evaluate natural language, accepted-inference plausibility, full FAUSTUS/KODIAK, H2/H3, general runtime advantage, or historical failure causes.

## Implementation and audits

`scripts/run_faustus_r75_h1.py` implements the gated runner. It checks the human-review freeze gate before archive/model access, validates archive hashes, pins the MiniLM ONNX and tokenizer artifacts, uses static right padding of length 128 with batch size 1, records active/sequence token lengths and timings, and refuses to overwrite an output directory. It saves story-level predictions, fitted linear heads, F vocabularies, bootstrap draws, environment details, model capacities, and checksums. Its data-free self-check exercised Parser A, the fixed query grammar and a marker positive without loading model assets or writing corpus rows.

A code review caught and corrected a macro-F1 bug before any scored execution: the source/target heads are binary and must use the two observed role labels in group CV rather than averaging over the five relation labels. Training-side token lengths were also added to the output record. These changes have not touched a generated R75 dataset because none exists.

`scripts/verify_faustus_r75_h1.py` is a separate replay implementation. It requires the run, evaluation archive, development archive, registry, and model asset directory. It checks run/source/registry/model hashes; verifies development/evaluation archive manifests and `SHA256SUMS`; binds the saved corpus audit reports to those archive and registry digests; independently rebuilds fixed-padding MiniLM embeddings and fold-fitted TF-IDF features, reselects C with the registered grouped folds, refits every B/F seed/head, compares fitted coefficients/vocabularies, and replays all A/O/B/F text-to-edge predictions. It then independently interprets relation paths without importing the marker DFA and recomputes per-story/aggregate metrics, H1 status, and the seeded cluster bootstrap. It checks saved artifact byte counts and timing-summary arithmetic. It cannot independently reproduce the historical wall-clock durations or OS peak RSS from saved outputs; those remain environment measurements requiring a clean timing replay. The five pre-existing hand-authored path fixtures (including cycles, duplicates, missing paths, wrong constraints, and two collision targets) all match the independent relational oracle across every fixture target. **This expanded verifier has not been exercised against a real, authorized archive**, so any future scored output must remain provisional until that replay passes.

The current v8 r7 registry refreshes the source-crosswalk binding without changing exact forms; its audit is `FAIL_DO_NOT_GENERATE` because all 140 independent semantic review decisions are pending. The runner was explicitly exercised against that registry: it stopped at the freeze gate, exited nonzero, and created no output. No evaluation data were accessed. The H1 run status remains `NOT_RUN`, not FAIL and not PASS.

## Reproduction checks completed

```text
/tmp/r75env/bin/python -m py_compile scripts/run_faustus_r75_h1.py scripts/verify_faustus_r75_h1.py  PASS
/tmp/r75env/bin/python scripts/run_faustus_r75_h1.py --self-check                              PASS
Independent direct-path replay vs relational oracle: 5 authored fixtures, all graph targets       PASS
Independent B/F estimator fit/predict smoke on six in-memory toy strings                      PASS
R75 r6 frozen-registry gate check                                                                 BLOCKED as expected; no output created
```

The six-string B/F smoke only checks that the independent estimator factories fit and predict; it is not an R75 example or a model-quality result. The refit/replay verifier itself has not yet run end to end because the registry gate prevents creating the data it requires.

On 2026-12-07, the seven already-pinned public MiniLM files were fetched to a temporary directory outside the repository and all sizes/SHA-256 digests matched the project manifest. This removes a later asset-availability step after human review, but it does not establish ONNX inference compatibility: the model was not loaded or invoked, and no R75 corpus/model run occurred. See the [asset audit](../results/r75_pinned_model_asset_audit_20261207_r1/README.md).

No full benchmark command is currently authorized by the repository gates. Once the registry is independently reviewed and frozen, first generate the development archive and pass `scripts/verify_faustus_r75_corpus.py`; then run the development stage and independently replay it with all source artifacts explicitly supplied:

```bash
python scripts/verify_faustus_r75_h1.py \
  --run results/r75_h1_development_YYYYMMDD_r1/run_001 \
  --archive results/r75_development_YYYYMMDD_r1 \
  --development results/r75_development_YYYYMMDD_r1 \
  --registry experiments/faustus_r75/template_registry_candidate_v8_r7.json \
  --model-dir /path/to/pinned-minilm-assets
```

Confirmation generation and scoring require the registered development gate and a fresh confirmation archive. Preserve all attempts in new immutable result directories.

## Next research action

Exercise the expanded verifier against a real, authorized frozen archive and reconcile any replay differences before accepting an H1 result. Add a separate timing rerun path so architecture comparisons can use complete-route measurements under the recorded hardware/backend conditions. The 140-item semantic registry review remains the human prerequisite; no corpus generation, model fitting, or evaluation work may bypass it. A separate data-free audit found that r7 `primary_triggers` lists are replicated label-level inventories rather than form-specific annotations; resolve the annotation intent and include the trigger-surface audit in independent review before freeze. This is a metadata concern, not a semantic rejection or automatic split-leakage ruling. The overall research goal remains **ACTIVE**.

## Addendum — source-only implementation audit (2026-12-07)

A source-level review of runner, corpus verifier, H1 replay verifier, and preregistration amendments found no code-level defect that changes H1 adjudication or bypasses the registry gate. The runner checks `PASS_FREEZE_GATE` and independently audits the development archive before model load; confirmation also requires its registered development gate and a separately audited evaluation archive. The independent H1 verifier rebuilds MiniLM/TF-IDF features and grouped refits, checks parameters/predictions, recomputes path outcomes/metrics/bootstrap, and checks timing-summary arithmetic. This remains static review only: it did not read data/assets, execute a model, or replay a real authorized archive. See [static audit](../results/r75_runner_static_audit_20261207_r1/README.md).

The audit clarifies the descriptive timing boundary. Per-story route time is assembled from separately timed components. Evaluation tokenization/encoder calls are included for B; data loading, model loading, offline fit, and training feature construction are outside the per-request route time. The verifier cannot reproduce elapsed wall time or OS peak RSS; it checks saved timing arithmetic and that a positive RSS value exists. Since R75 has no speed gate, this does not alter its registered H1 status. Do not reuse these values as architecture-efficiency evidence. Any later full-path efficiency comparison needs a fresh preregistered timing worker with an explicit load/amortization boundary and independent measurement replay. The human review gate remains closed; H1 remains `NOT_RUN`.


A follow-up static gate-hardening cycle added Amendment 007 and strengthened `verify_faustus_r75_template_registry.py` to require per-form reviewed trigger phrases and accepted adjudications for all exact cross-split phrase overlaps. Syntax compilation and whitespace checks passed, but no behavioral tests were run. Existing r7 remains pre-data and cannot pass the new amendment hash/field requirements; a new candidate with returned independent review is required. See [remediation record](../results/r75_trigger_freeze_gate_remediation_20261207_r1/README.md).


Amendment 008 now requires an approved semantic-review role string to identify an independent human, and the registry verifier binds that amendment. This is only a self-declaration check; identity, affiliation, and conflict status must be verified from the external review record. Syntax compilation passed, but behavioral tests were not run. See [reviewer-role gate record](../results/r75_reviewer_role_gate_20261207_r1/README.md).
