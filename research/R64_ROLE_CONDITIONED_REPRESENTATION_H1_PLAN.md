# R64 role-conditioned contextual representation H1 development plan

Status: **PREREGISTERED BEFORE R64 DATA GENERATION OR SCORING.** This is a fresh H1 development cycle following the frozen R63 development result. R63 dev and confirmation sets are permanently retired for R64; no row, model output, or open set will be reused as R64 evaluation data. H3-v2 remains a separate structured-input result.

## Motivation and boundary

R63 H1 found the frozen pooled MiniLM representation at 58.375% exact answer accuracy, below its simple cue parser (62.198%) and sparse TF-IDF baseline (67.927%). It classified relation identity correctly (100%) but source direction at only 43.568%. This motivates a new, falsifiable representation construction: candidate-conditioned entity roles and a contrastive “no edge for this orientation” class. The result can test whether R63's observed direction failure was specific to pooled sentence representation. It cannot show that historical methods failed because of representation quality.

## H, T, D, C, U

- **H:** with the same frozen MiniLM encoder and same fixed graph executor, candidate-role-conditioned representations improve exact relation-and-direction query accuracy over the frozen cue parser on newly written held-out template lineages.
- **T:** train on the hash-pinned R63-v5 train set (12,000 graph clusters; fact template lineages 0–7). Generate a new 4,800-cluster development set using seed 6416 and only R64 template IDs 16–19 for facts, rules and queries. Use the approved 24 schema × 2 orientation cells, 100 clusters per cell, paired TRUE/UNKNOWN queries and fresh entity IDs. The new data use only the frozen CC0 manifest in `experiments/r63_text_to_graph/template_manifest_r64_v1.json`. No R63 dev/confirmation row is reused. Confirmation data are not generated in this phase.
- **D:** **H1 PASS** requires O=100%; C mean exact answer accuracy ≥90%; C−A ≥3 percentage points with paired cluster-bootstrap 95% lower bound >0; and C edge macro-F1 ≥0.85. **H1 FAIL** if O is inadequate or C misses a required quality/effect boundary under the frozen rule; otherwise UNCERTAIN. B (the R63 pooled MiniLM readout) and F (sparse TF-IDF) are prespecified controls, not replacement baselines. If F exceeds C, report that result plainly; this protocol does not tune C against development.
- **C:** role markers may not be understood reliably by the frozen encoder; the NONE contrast may cause over-abstention; new template grammar may be syntactically novel but semantically easier/harder; sparse lexical features may generalize as well or better.
- **U:** one generated finite-relation task with four new fact/rule/query surface templates per family, one primary reviewer, no independent human agreement, one pretrained encoder, CPU host. No natural benchmark, H2 runtime transfer, H3 architecture comparison, broad OOD, or historical cause is established.

## Frozen candidate systems

All systems predict each fact relation and ordered source/target roles, then use the same one-step typed-join executor and the same query/rule parsers. Answer accuracy is the primary outcome; joint relation×direction edge macro-F1 and parser accuracy are diagnostics.

- **A:** unchanged R63 train-only cue parser implementation.
- **F:** unchanged R63 sparse TF-IDF+logistic implementation and settings.
- **B:** unchanged R63 pooled MiniLM + two logistic heads; frozen revision, tokenizer, text normalization, 128-token truncation, mean pooling, regularization, and three seeds.
- **C:** for every training fact produce two inputs, one with the known source entity normalized as `[E1]` and target as `[E2]`, the other with those roles reversed. Label the correct candidate with the gold relation and its reversed candidate `NONE`. At inference, encode both candidate orientations and score their five-way relation-or-NONE distributions. Select the orientation with the largest `max_relation_logit - NONE_logit`; output that candidate's argmax relation. A tie, two NONE choices, or invalid relation is an incorrect prediction. Fit one L2 multinomial logistic head, C=1.0, lbfgs, max_iter=2000, for each seed 11/23/37. The frozen MiniLM encoder supplies features only; no finetuning, prompting, external service or attention-free claim.
- **O:** gold relation/direction facts with the same executor, diagnostic only.

## Leakage, readiness and analysis

Before scoring, independently verify exact generated text rendering against the R64 manifest, closure labels, unique IDs, row counts, 48-cell balance, 4,800 labels per class, template-lineage exclusion, and zero entity overlap with training and retired sets. Audit should check generated entity IDs against all prior R63 artifacts without using prior examples as R64 observations. Record the single-reviewer limitation.

Train features/heads only on R63-v5 training rows. R64 dev may be scored once after audit. Use three fixed seeds and 10,000 paired cluster bootstrap resamples (seed 64161) for C−A, C−B and C−F exact-answer differences. Preserve model state, per-example raw predictions, bootstrap draws, full-path timing, peak RSS, serialized bytes, environment, all hashes, and failed attempts. Descriptive timing processes the first 200 R64 clusters, batch size 1, and includes tokenizer, both candidate encodings, feature assembly, relation decision, graph construction, query/rule parsing, execution, and output. Record offline teacher encoding separately; do not interpret this as H2 speedup.

## Execution and continuation

First commit this plan and manifest before generating the R64 set. If data audit fails, preserve and report it; fix only with a new version, new seed, and preregistration. If the candidate is adequate and H1 passes or remains uncertain, review the frozen results and write a distinct H2 plan before any transfer/student training or confirmation access. If it fails, preserve the failure and select a different representation construction or task. Do not reuse opened R64 dev for tuning or confirmation. The overall Legacy Architecture Revival objective remains active.

## Pre-score clarification 001 — candidate decision rule

For each fact, the source-first and source-second candidate encodings each yield five-class linear scores (four relation labels plus `NONE`). For a candidate, define its margin as `max(relation scores) - NONE score`. Select the candidate with the larger margin; an exact margin tie abstains. If the selected candidate's highest-scoring class is `NONE`, abstain. Otherwise output that candidate's relation and orientation. Any abstention is an incorrect edge and therefore contributes to incorrect query answers under the frozen executor. This specifies the previously registered tie/NONE rule; it changes no data, model, feature, seed, threshold, or comparison group. Added after data audit but before model fitting or scoring.

## Implementation correction 001 — run 001 pre-score aggregation failure

Run 001 completed the registered offline feature extraction and head fits, preserving its six learned heads and feature artifacts, then stopped before any metrics or prediction archive was written. The fixed A route returned tuple pairs while the shared evaluator consumes relation/direction dictionaries. Run 002 normalizes only that representation at the method-output boundary. Training examples, feature computation, fitted algorithms, models, seed, thresholds, development data, and H1 decision remain unchanged. Run 001's partial model artifacts and traceback are retained; no development score was available at correction time.

## Environment recovery addendum 002 — run 001 artifacts not recoverable

After the managed workspace was replaced, the GitHub PR branch was cloned into the fresh `/workspace`. The clone is clean at commit `619637bc03d9e922426e71742d938b417442ede9`, but the uncommitted R64 development JSONL and run-001 partial joblib files were absent. The R64 generator is deterministic and frozen; regenerate the development corpus from seed 6416 and require the preregistered SHA-256 `ddb1fe67d724d0b51b4b86510eb7cf1b3a150a7c6472ddc5806065f8902b4c20` plus independent audit PASS before any fit. The earlier run 001 had stopped before metrics/predictions; its partial fitted weights cannot be recovered and will not be used. Record this as an environment-loss deviation, refit from the frozen train source in a fresh run directory, and retain `run_001/attempt.json` as a non-result. No model score or decision existed before the workspace loss.

## Post-score implementation corrections and authoritative run

Runs 002–004 exposed sequential output/evaluation defects before any valid result archive: run 002's session and logs were lost; run 003 confirmed malformed A prediction assembly; run 004 confirmed that the evaluator incorrectly treated flattened per-fact predictions as per-cluster lists. Their partial outputs and later-observed causes are preserved in each attempt record. Run 005 completed aggregate scoring but omitted the O oracle from `predictions.jsonl`; independent replay stopped at that omission, so its score remains provisional. The runner now slices flat predictions by each row's fact count and writes per-example O facts and answers. Run 006 uses that corrected runner; it is the only authoritative scored archive. Its saved outputs independently replay with zero errors over all 4,800 clusters. These fixes change only serialization/evaluation plumbing, not training data, features, fitted algorithms, seeds, thresholds, or registered hypotheses. The H1 decision is FAIL; details and full artifacts are in [the run 006 report](../results/r64_role_conditioned_h1_20261205_r1/README.md).
