# R8 post-hoc score-separation diagnostic

Date: 2026-12-06  
Status: **EXPLORATORY DESCRIPTIVE ONLY; viewed development split.** This diagnostic replays frozen checkpoints on the already opened R8 development inputs. It does not fit or update a model, authorize threshold changes, revise the registered feasibility decision, or use confirmation/test data.

## Method

The three archived fp16 checkpoints were loaded with the original DistilBERT encoder, added subject/object marker tokens, and trained 155-way sigmoid classifier head. The fixed base-model files were restored from revision `12040accade4e8a0f71eabdb258fecc2e7e948be` and matched the pre-existing R27 SHA-256 ledger. The script reconstructs the 2,334 ordered-pair dev rows from archived inputs, computes the frozen scores, and requires exact row-ordered agreement with every saved R8 B-seed pair prediction at the original 0.5 threshold before writing the report.

The exploratory global-threshold sweep is shown only to diagnose the all-negative output. Its maximizing threshold was selected on the same viewed dev labels and is not a deployable setting or a confirmatory result.

## Results

Each seed scored 515 gold positive labels against 358,921 negative property slots. At the registered 0.5 threshold, every seed predicted zero positive labels, reproducing the saved outputs exactly.

| Seed | Micro ROC AUC | Positive score median / 90th percentile | Max positive score | Max negative score | Dev-only max micro-F1 (threshold; exploratory) |
|---:|---:|---:|---:|---:|---:|
| 17 | 0.6872 | 0.01287 / 0.01649 | 0.02395 | 0.02431 | 0.0305 (0.022) |
| 23 | 0.6984 | 0.01207 / 0.01850 | 0.03114 | 0.03135 | 0.0515 (0.022) |
| 29 | 0.7590 | 0.01304 / 0.02148 | 0.03246 | 0.03303 | 0.0803 (0.021) |

The maximum negative score exceeds the maximum positive score in every seed, so no single global threshold on these scores can perfectly recover the development positives. The viewed-dev best F1 remains very low and is itself optimistic because it chooses a threshold against these labels. This suggests the R8 failure is not explained solely by using 0.5; it does not identify whether the cause is optimization, class imbalance, label sparsity, loss/threshold calibration, architecture, truncation, or corpus/task ambiguity. The micro AUC values indicate some aggregate ranking signal, but do not establish adequate extraction quality.

## Decision boundary

R8 stays `FEASIBILITY_FAIL_CANDIDATE_ONLY`; H1 remains `NOT_CONFIRMED`, H2/H3 remain `NOT_RUN`, and no historical failure cause is established. Do not tune or select a new threshold on this dev set. A future label-imbalance/calibration study requires fresh train-only development and a newly preregistered held-out split. The report is not a replacement for such a study.

## Reproduction

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  python scripts/audit_webnlg_r8_score_separation.py \
    --output results/webnlg_relation_h1_feasibility_20261204_r3/score_separation_audit_posthoc.json
```

The base model artifact hashes and each checkpoint shard hash are in the JSON report. Inputs and the output archive remain subject to the upstream WebNLG CC BY-NC-SA 4.0 notice.
