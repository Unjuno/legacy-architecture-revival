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

`scripts/verify_faustus_r75_h1.py` is a separate replay implementation. It requires the run, evaluation archive, development archive, registry, and model asset directory. It checks run/source/registry/model hashes; verifies development/evaluation archive manifests and `SHA256SUMS`; binds the saved corpus audit reports to those archive and registry digests; verifies prediction/story/fact/query IDs and embedded gold values; independently interprets relation paths without importing the marker DFA; and recomputes per-story/aggregate metrics, H1 status, and the seeded cluster bootstrap from archived predictions. It checks byte counts for saved learned artifacts and the arithmetic used to summarize per-route timings. It cannot independently reproduce wall-clock durations or OS peak RSS from saved outputs; those remain environment measurements requiring a clean rerun. The five pre-existing hand-authored path fixtures (including cycles, duplicates, missing paths, wrong constraints, and two collision targets) all match the independent relational oracle across every fixture target. **The full preregistered verifier has not been exercised against a real, authorized archive**, and timing measurement reproducibility still needs that replay. Therefore any future scored output must remain provisional until the audit is run against a real archive.

The current v8 r6 registry audit is still `FAIL_DO_NOT_GENERATE` because all 140 independent semantic review decisions are pending. The runner was explicitly exercised against that registry: it stopped at the freeze gate, exited nonzero, and created no output. No evaluation data were accessed. The H1 run status remains `NOT_RUN`, not FAIL and not PASS.

## Reproduction checks completed

```text
/tmp/r75env/bin/python -m py_compile scripts/run_faustus_r75_h1.py scripts/verify_faustus_r75_h1.py  PASS
/tmp/r75env/bin/python scripts/run_faustus_r75_h1.py --self-check                              PASS
Independent direct-path replay vs relational oracle: 5 authored fixtures, all graph targets       PASS
R75 r6 frozen-registry gate check                                                                 BLOCKED as expected; no output created
```

No full benchmark command is currently authorized by the repository gates. Once the registry is independently reviewed and frozen, first generate the development archive and pass `scripts/verify_faustus_r75_corpus.py`; then run the development stage and independently replay it with all source artifacts explicitly supplied:

```bash
python scripts/verify_faustus_r75_h1.py \
  --run results/r75_h1_development_YYYYMMDD_r1/run_001 \
  --archive results/r75_development_YYYYMMDD_r1 \
  --development results/r75_development_YYYYMMDD_r1 \
  --registry experiments/faustus_r75/template_registry_candidate_v8_r6.json \
  --model-dir /path/to/pinned-minilm-assets
```

Confirmation generation and scoring require the registered development gate and a fresh confirmation archive. Preserve all attempts in new immutable result directories.

## Next research action

Close the full verifier gap before accepting any H1 run: independently recompute the H1 decision from story-level scores and bootstrap, audit timing arithmetic against per-story components, validate capacity fields against saved artifact byte sizes, and check all run/code/lock/model/archive hashes. Separately, the semantic registry review remains an external prerequisite; no model or scoring work should bypass it. The overall research goal remains **ACTIVE**.
