# R1 synthetic surface-to-KODIAK H1 screen

**Registered decision: FAIL for this synthetic task.** This is not a natural-language result, a full FAUSTUS result, a test of efficiency, or evidence about the historical cause of past performance limits.

## Hypothesis and protocol

- **H:** With Norvig's partial Figure-8 marker recognizer and Table-3 collision proposer fixed, a learned primitive-link extractor improves Double-Elaboration target-candidate accuracy over a frozen lexical rule extractor on held-out cue families.
- **T:** Evaluate positive, N1 near-miss and N2 disjoint graphs with 0–2 `D` links on each path flank. Use 1,350 unique generated graphs (450 per class), five graph-generation seeds and five model seeds. The same 1,350 graph cases are evaluated under each of the five model fits; the resulting 6,750 per-system rows are not 6,750 independent graphs. Argument spans are supplied; only one of eight link labels is extracted from each synthetic statement.
- **D:** PASS required at least +2 pp target accuracy for B over A, a hierarchical paired bootstrap 95% CI above zero, positive gain for at least four of five model seeds, and higher B relation-edge macro-F1. FAIL was pre-defined when the CI upper bound was at or below zero.
- **C/U:** The language is project-authored and finite; argument recognition and direction are controlled; the marker implementation is partial; rule-cue coverage was not fully operationalized in the written protocol; no external text or model knowledge is tested. This study cannot establish historical causation.

The source boundary is Norvig (1989), “Marker Passing as a Weak Method for Text Inferencing,” DOI [10.1016/0364-0213(89)90024-4](https://doi.org/10.1016/0364-0213(89)90024-4), Table 1 (printed p. 595), Tables 2–3 (pp. 599–600), Figure 8 and §8.2 (p. 601). The experiment uses the project's existing partial DFA and proposer, not a complete KODIAK agenda.

The protocol is [R1_SYNTHETIC_SURFACE_H1_PLAN.md](../../../research/R1_SYNTHETIC_SURFACE_H1_PLAN.md), registered at `b79d2d97a69224425a886b2c0eff754878970742` and amended before implementation/data at `15230b7d413b3c94a05727b8436066eecb54ab18`. The evaluator was committed before input creation. Locked train/validation rows and 1,350 evaluation queries were generated without fitting or scoring, hashed, and committed before the first evaluation run. See [input manifest](../locked_inputs_20261204/input_manifest.json). The development fixtures reported 36 checks passing.

## Result

| System | Target accuracy | Positive | N1 near-miss | N2 disjoint |
|---|---:|---:|---:|---:|
| O: gold typed graph | 100.0% | 100.0% | 100.0% | 100.0% |
| A: exact family-0 phrase rules | 66.7% | 0.0% | 100.0% | 100.0% |
| B: word/character TF-IDF + logistic regression | 66.7% | 0.0% | 100.0% | 100.0% |

B minus A is **0.0 percentage points**. The paired hierarchical bootstrap interval is **[0.0, 0.0] pp**; each of the five model-seed gains is 0.0 pp. B therefore fails the preregistered target-level criteria even though its relation-label macro-F1 is higher than A's. The status is **FAIL**, scoped to this task and implementation.

At the assertion-label level over 81,000 repeated-seed test rows, B's eight-label macro-F1 is **0.202**, micro-F1 **0.389**, and accuracy **0.389**. It predicts `D` (F1 0.616) and `S` (F1 1.000), but predicts none of `I`, `C`, `F`, `V`, `=`, or `#`. It consequently cannot complete the required positive I–D*–S–C–D* paths and proposes no positive target. The exact gold graph O still obtains 100%, which shows the fixed recognizer can solve these generated cases when supplied correct links; the observed primary failure is upstream graph construction.

The edge-adjacency micro-F1 is 0.259 for B versus 0 for A, with B precision 0.194 and recall 0.389. A's cue rule only recognizes family-0 phrases, so every family-7 test cue is missed. A post-hoc sensitivity audit using the full cue registry as an exact rule table recognizes all 16,200 statements and reaches 100% target accuracy on the same 1,350 graphs. This audit is **diagnostic, not the registered primary result**; it exposes how strongly the outcome depends on the underspecified/weak A cue coverage. A fair next study must define a competent rule baseline before locking data and must avoid giving either method test-family lexical knowledge through a shared cue registry.

Thus this result does not show that a learned representation improves the fixed mechanism. It shows that B generalizes to a subset of cue types, but not enough to construct complete multi-edge paths. The full-cue lexical diagnostic also shows that the synthetic statements expose their labels in a way a comprehensive rule table can exploit.

## Costs and limitations

The run did **not** archive reliable per-stage latency, peak RSS, serialized model size, energy, or hardware/clock details. No speed, memory, or efficiency conclusion is available. Offline C selection chose `0.1` for all five model seeds; validation macro-F1 was 0.7083. Runtime measurements must be added to a future pre-registered run and must include the full input-to-candidate path.

Other limits: no independent natural-language annotation, no external corpus, no entity or argument extraction, no semantic direction prediction, no agenda acceptance, no H2 deployment path, no H3 neural comparison, and no historical-causation test. The five model seeds reuse the same 1,350 graphs. This is feasibility evidence only, not real-language generalization or confirmation.

## Reproduction and artifacts

From the repository root, with pinned dependencies in `requirements.txt`:

```bash
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  python experiments/faustus_minimal/surface_extraction_h1.py \
  --data results/faustus_surface_h1/locked_inputs_20261204 \
  --out results/faustus_surface_h1/reproduction_run

python scripts/verify_surface_extraction_h1.py
```

Primary raw files: `predictions.jsonl`, `edge_counts.jsonl`, `statements.jsonl`, `statement_predictions.jsonl`, and the locked input directory [`../locked_inputs_20261204`](../locked_inputs_20261204/). `summary_recomputed.json`, `relation_label_metrics.json`, and `verification.json` are derived reports. The post-hoc full-cue diagnostic is in [`posthoc_fullcue_rule_20261204`](../posthoc_fullcue_rule_20261204/). Failed launches and their resolutions are retained in [`failed_runs`](../failed_runs/); one failed aggregation run's byte-identical prediction files remain archived and were used for recomputation.

The verifier checks locked input hashes, the pre-evaluation script hash from Git history, prediction counts, class-stratified metrics, relation-label and edge metrics, and the degenerate bootstrap result. It does not prove natural-language validity or efficiency.
