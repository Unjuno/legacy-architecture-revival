# R75 H1 implementation static audit

Date: 2026-12-07. **STATIC_REVIEW_COMPLETE / NO SCORING / REVIEW GATE STILL CLOSED.** This is a source-level audit of the registered runner and verifiers, not an independent template review, execution test, or benchmark.

## H / T / D / C / U

- **H:** The current R75 runner enforces the pre-data freeze and corpus-audit gates and implements the registered H1 comparison; any defects in the workflow or measurement boundary must be recorded before a real archive is admitted.
- **T:** Statically trace argument validation, registry/data/model access order, feature construction, route prediction, path execution, metric/bootstrap computation, and independent replay checks in the pinned scripts and amendments. Generate no rows, load no model assets, and run no model or test.
- **D:** Confirm gate ordering and code/protocol correspondence, list any missing verification or cost components, and decide whether the implementation is ready for a future authorized archive. A clean review cannot substitute for human semantic approval or an executed verifier replay.
- **C:** The static reading may miss runtime, library, data, or host-specific behavior. It does not prove that a valid frozen registry or real archive will pass.
- **U:** No corpus examples, model weights, predictions, or evaluation data were opened. This audit makes no H1/H2/H3 outcome claim and no historical-cause claim.

## Findings

### Gate order and registered computation

The runner resolves required paths and refuses an existing output directory, checks the registry's `PASS_FREEZE_GATE` status, and independently audits the development archive before loading the model (`scripts/run_faustus_r75_h1.py`, lines 346–383). Confirmation additionally requires an evaluation archive and gate file and audits them before fitting/scoring. This is consistent with the registered no-generation/no-scoring boundary; the independent human review is still a required upstream input.

For B, input entity IDs are normalized to positional placeholders, then a pinned MiniLM ONNX embedding feeds three grouped-CV logistic heads for edge label/source index/target index. F applies word/character TF-IDF through the corresponding pipeline. A is called on raw sentence text, while O receives gold edges. All routes share the fixed query parser and marker executor (`run_faustus_r75_h1.py`, lines 376–503). The H1 verifier independently rebuilds encoder/TF-IDF features, refits models, compares parameters and predictions, recomputes path answers, metrics, bootstrap draws, and artifact-size arithmetic (`scripts/verify_faustus_r75_h1.py`, lines 139–220, 303–400, 530–608). The corpus verifier separately checks directed edges, text/ID correspondence, query rendering and graph answers.

### Measurement boundary

R75's registered primary outcome is H1 accuracy, not an efficiency gate. The runner records model asset load, training/evaluation encoder work, fitting, process CPU time, startup wall time, route component totals, model bytes and process peak RSS separately. Its per-story route duration is **assembled from separately timed components**: ID normalization, B encoding for B routes, relation/argument prediction, shared query parsing, graph construction and marker calls (`run_faustus_r75_h1.py`, lines 433–503, 523–528). Input JSONL loading, model load, offline fitting and training feature construction are outside that route duration. Evaluation tokenization/encoder calls are charged to B routes; the `x_eval` array assembly/cast is not separately timed. Shared setup is reported separately or is not charged to an individual request.

The H1 verifier checks stored route-time vector shape and arithmetic summaries but cannot reproduce elapsed wall time or OS peak RSS from saved predictions; it only checks that peak RSS is present and positive (`verify_faustus_r75_h1.py`, lines 571–608). Therefore these numbers can support R75's descriptive component profile but cannot be treated as an independently replayed full-request latency result. The protocol has no R75 speed pass criterion, so this does not invalidate the registered H1 study. Any future integrated H2/H3 or deployment-efficiency claim must use a separate preregistered timing worker that measures complete request boundaries in fresh processes, explicitly treats shared load and offline extraction/amortization, and has independent raw-timing/RSS replay.

### Decision

No static code defect was found that changes the registered H1 outcome or bypasses the existing freeze gate. This is a **conditional static readiness finding only**: no real archive has been run through the expanded H1 verifier, and no valid freeze registry exists. R75 remains H1 `NOT_RUN`; H2/H3 remain untested. Continue only source/mechanics work until an independent human review and freeze audit are supplied.

## Reviewed sources

| File | SHA-256 |
|---|---|
| `scripts/run_faustus_r75_h1.py` | `af29c0a6d50332b6b93679ccd9e107f3e153543aea996c8d3569bdd5031f48d2` |
| `scripts/verify_faustus_r75_h1.py` | `007d5cf890dbf937825f1f52e31eee57aaa4ffd16ac61296dcdd1e60a445fd55` |
| `scripts/verify_faustus_r75_corpus.py` | `4ac0108764bd451c7df619631cf3dc5e11e554edb9f1e08afc7d11a971fd1a79` |
| `scripts/verify_faustus_r75_template_registry.py` | `d21b8895cfa3c6728850519c0ea2d6b914bc9c4f44769e6d01cf5ecc3f5c14b3` |
| `research/R75_PREREGISTRATION_AMENDMENT_001.md` | `30937d3716b5882712796bb67694dafe47d82094260fc796d0bd3f8ee745ec1d` |
| `research/R75_PREREGISTRATION_AMENDMENT_005.md` | `04a28e8bbcc533c84628411cb17250d12c00d37b5d279a289706b0f51ac306f5` |
| `research/R75_H1_RUNNER_IMPLEMENTATION.md` | `8261cf4a885b221ccf40db992490c63644e21fcbaf0771ea197c439e4d5f7cf5` |

No model or corpus assets were read by this source-only review. `SHA256SUMS` binds this report and `metadata.json`.
