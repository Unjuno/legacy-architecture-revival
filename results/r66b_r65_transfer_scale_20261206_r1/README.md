# R66b R65 transfer scale screen

**Status: PASS_DATA_AUDIT / SCORES_NOT_RUN.** Protocol/code commit `cffb6ac` preceded data generation. R66b holds the hidden rule program fixed at the R65 teacher's seed 6530, uses fresh graph/data seed 8666 and entity namespace `r66bscale_`, and corrects the prediction writer with an exact count-and-uniqueness guard. The pre-data program-match check independently reconstructed seed 6530 and matched all three R65 extracted tables. The generated corpus contains 600 clusters / 4,800 queries / 201,600 unique entities; independent audit passes with zero errors and confirms no entity overlap with R65 train/dev/confirmation. Raw data, audit, manifest, provenance and hashes must be committed before scoring. No model predictions, timing or memory measurements have been generated.

## Question

Does the fixed R65 v3 teacher-derived 16-rule table retain answer quality and complete-request throughput against its fixed query-marked R-GCN teacher as graph size rises, with the exact underlying rule program held constant?

This is a one-program synthetic scale-sensitivity screen. It does not establish H1, H3 versus a simple MLP, natural-language extraction, or historical failure causes. The broader research goal remains ACTIVE.

## Frozen design

See [R66b preregistration](../../research/R66B_R65_RULE_SCALE_PREREGISTRATION.md). It specifies 600 fresh graph clusters, 100 each at N=32, 64, 128, 256, 512 and 1,024; data seed 8666; fixed hidden program seed 6530; and fixed R65 teacher seeds 41, 53 and 67. The independent data auditor checks that the oracle and all three extracted tables match, verifies no entity overlap with R65 train/dev/confirmation, and audits exact edge counts, disjoint witnesses, distractor counts and query labels. Do not train, extract, select, tune, alter rules, or reuse R66 data.

Reproduce the program identity check before any R66b data generation:

```bash
/tmp/r65env/bin/python scripts/verify_r66b_program_match.py \
  --output /tmp/r66b_program_match_reproduction.json
```

Per-size gates are teacher accuracy ≥95%, student no more than 1 pp below teacher, paired graph-cluster bootstrap upper 95% bound for teacher-minus-student ≤1 pp, and student full-request throughput ≥2× teacher. The bootstrap is stratified by size (10,000 resamples, seed 8667). A screen PASS requires all six size strata and all three seeds to pass. Peak RSS for 100 N=1,024 requests is descriptive, not a gate. Energy is measured only if a calibrated meter is available.

## Frozen commands

Generate the fresh dataset only after the protocol implementation is committed. Audit it, then commit the raw files and audit before scoring.

```bash
/tmp/r65env/bin/python experiments/r65_neural_to_rule/generate_r66b_scale.py \
  --config experiments/r65_neural_to_rule/r66b_scale_config.json \
  --output results/r66b_r65_transfer_scale_20261206_r1/data

/tmp/r65env/bin/python scripts/verify_r66b_scale_data.py \
  --data-dir results/r66b_r65_transfer_scale_20261206_r1/data \
  --report results/r66b_r65_transfer_scale_20261206_r1/data_audit.json
```

After the audited-data commit, score once, bootstrap, independently replay every prediction and bootstrap draw, then measure six isolated memory workers:

```bash
/tmp/r65env/bin/python scripts/evaluate_r66b_scale.py \
  --data results/r66b_r65_transfer_scale_20261206_r1/data/scale.jsonl \
  --data-audit results/r66b_r65_transfer_scale_20261206_r1/data_audit.json \
  --output results/r66b_r65_transfer_scale_20261206_r1/evaluation/metrics.json

/tmp/r65env/bin/python scripts/bootstrap_r66b_scale.py \
  --predictions results/r66b_r65_transfer_scale_20261206_r1/evaluation/predictions.jsonl \
  --output results/r66b_r65_transfer_scale_20261206_r1/evaluation/paired_bootstrap.json

/tmp/r65env/bin/python scripts/verify_r66b_scale_outcomes.py \
  --data results/r66b_r65_transfer_scale_20261206_r1/data/scale.jsonl \
  --data-audit results/r66b_r65_transfer_scale_20261206_r1/data_audit.json \
  --predictions results/r66b_r65_transfer_scale_20261206_r1/evaluation/predictions.jsonl \
  --metrics results/r66b_r65_transfer_scale_20261206_r1/evaluation/metrics.json \
  --bootstrap results/r66b_r65_transfer_scale_20261206_r1/evaluation/paired_bootstrap.json \
  --report results/r66b_r65_transfer_scale_20261206_r1/evaluation/independent_verification.json

mkdir -p results/r66b_r65_transfer_scale_20261206_r1/memory
for seed in 41 53 67; do
  for route in teacher student; do
    /tmp/r65env/bin/python scripts/profile_r66b_scale_memory.py \
      --route "$route" --seed "$seed" \
      --data results/r66b_r65_transfer_scale_20261206_r1/data/scale.jsonl \
      >> results/r66b_r65_transfer_scale_20261206_r1/memory/measurements.jsonl
  done
done

/tmp/r65env/bin/python scripts/verify_r66b_scale_memory.py \
  --measurements results/r66b_r65_transfer_scale_20261206_r1/memory/measurements.jsonl \
  --report results/r66b_r65_transfer_scale_20261206_r1/memory/independent_verification.json

/tmp/r65env/bin/python scripts/adjudicate_r66b_scale.py \
  --metrics results/r66b_r65_transfer_scale_20261206_r1/evaluation/metrics.json \
  --bootstrap results/r66b_r65_transfer_scale_20261206_r1/evaluation/paired_bootstrap.json \
  --data-audit results/r66b_r65_transfer_scale_20261206_r1/data_audit.json \
  --outcome-audit results/r66b_r65_transfer_scale_20261206_r1/evaluation/independent_verification.json \
  --memory-audit results/r66b_r65_transfer_scale_20261206_r1/memory/independent_verification.json \
  --memory results/r66b_r65_transfer_scale_20261206_r1/memory/measurements.jsonl \
  --report results/r66b_r65_transfer_scale_20261206_r1/evaluation/adjudication.json
```

Record host, CPU clock/governor state, Python/PyTorch/NumPy versions, thread count, FP32 backend, exact commands, output hashes, and training/extraction costs carried forward from R65. Keep all failures and deviations in separate immutable attempt directories.
