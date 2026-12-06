# R66 R65 transfer scale screen

**Status: DATA_AUDIT_PASS / SCORES_NOT_RUN.** Preregistration and implementation were committed/pushed first (`2b628c6`). The frozen generator then produced 600 graph clusters / 4,800 queries / 201,600 unique entities. The independent audit passes with zero errors across all six entity-count strata. Raw data, oracle diagnostic, manifest, audit and hashes are to be committed before any scoring. No model predictions, timing or memory measurements have been generated.

**Attempt 001: ABORTED_BEFORE_SCORING.** The evaluator failed on a JSON `Path`/text read at startup before checkpoint loading or inference; it wrote no predictions or metrics and did not modify the audited data. The failure is preserved in [`attempt_001/`](attempt_001/). A pre-score [execution amendment](../../research/R66_EXECUTION_AMENDMENT_001.md) records the one-line correction, both source hashes and the unchanged decision criteria. Corrected evaluator must be pushed before scoring resumes.

## Question

Does the fixed R65 v3 teacher-derived 16-rule table retain answer quality and complete-request throughput against its fixed query-marked R-GCN teacher as graph size increases from 32 to 1,024 entities?

This is a one-program synthetic scale-sensitivity screen. It does not establish H1, H3 versus a simple MLP, natural-language extraction, or historical failure causes. The broader research goal remains ACTIVE.

## Frozen design

The preregistration is [R66](../../research/R66_R65_RULE_SCALE_PREREGISTRATION.md). It specifies 600 new graph clusters: 100 each at N=32, 64, 128, 256, 512 and 1,024; hidden-program seed 7650; data seed 7666; and fixed R65 teacher seeds 41, 53 and 67. The teachers and rule tables are hash-pinned. No training, extraction, tuning or R65 split reuse is allowed. Each graph has four node-disjoint, two-edge positive witness chains, exactly N/2 distractor edges per base relation, and one TRUE / one FALSE query per derived relation. Negative sampling uses rejection sampling, not an O(N²) candidate list.

Per-size gates are teacher accuracy ≥95%, student no more than 1 pp below teacher, paired graph-cluster bootstrap upper 95% bound for teacher-minus-student ≤1 pp, and student full-request throughput ≥2× teacher. The bootstrap is stratified by size (10,000 resamples, seed 7667). A screen PASS requires all six size strata and all three seeds to pass. Full-path timing comprises three passes per method and alternates teacher/student call order for each request. Peak RSS for 100 N=1,024 requests is descriptive, not a gate. Energy is measured only if a calibrated meter is available.

## Frozen commands

First generate data, audit it independently, and commit raw JSONL, oracle diagnostic, manifest, audit and hashes. Do not score before that data commit.

```bash
/tmp/r65env/bin/python experiments/r65_neural_to_rule/generate_r66_scale.py \
  --config experiments/r65_neural_to_rule/r66_scale_config.json \
  --output results/r66_r65_transfer_scale_20261206_r1/data

/tmp/r65env/bin/python scripts/verify_r66_scale_data.py \
  --data-dir results/r66_r65_transfer_scale_20261206_r1/data \
  --report results/r66_r65_transfer_scale_20261206_r1/data_audit.json
```

After the audited-data commit, run the fixed routes, then independent replay, bootstrap, and six separate isolated memory workers (teacher/student × seeds 41/53/67):

```bash
/tmp/r65env/bin/python scripts/evaluate_r66_scale.py \
  --data results/r66_r65_transfer_scale_20261206_r1/data/scale.jsonl \
  --output results/r66_r65_transfer_scale_20261206_r1/evaluation/metrics.json

/tmp/r65env/bin/python scripts/bootstrap_r66_scale.py \
  --predictions results/r66_r65_transfer_scale_20261206_r1/evaluation/predictions.jsonl \
  --output results/r66_r65_transfer_scale_20261206_r1/evaluation/paired_bootstrap.json

/tmp/r65env/bin/python scripts/verify_r66_scale_outcomes.py \
  --data results/r66_r65_transfer_scale_20261206_r1/data/scale.jsonl \
  --predictions results/r66_r65_transfer_scale_20261206_r1/evaluation/predictions.jsonl \
  --metrics results/r66_r65_transfer_scale_20261206_r1/evaluation/metrics.json \
  --bootstrap results/r66_r65_transfer_scale_20261206_r1/evaluation/paired_bootstrap.json \
  --report results/r66_r65_transfer_scale_20261206_r1/evaluation/independent_verification.json
```

Run the memory profiler once per route/seed and preserve each JSON line in `memory/measurements.jsonl`; then audit and adjudicate:

```bash
mkdir -p results/r66_r65_transfer_scale_20261206_r1/memory
for seed in 41 53 67; do
  for route in teacher student; do
    /tmp/r65env/bin/python scripts/profile_r66_scale_memory.py \
      --route "$route" --seed "$seed" \
      --data results/r66_r65_transfer_scale_20261206_r1/data/scale.jsonl \
      >> results/r66_r65_transfer_scale_20261206_r1/memory/measurements.jsonl
  done
done

/tmp/r65env/bin/python scripts/verify_r66_scale_memory.py \
  --measurements results/r66_r65_transfer_scale_20261206_r1/memory/measurements.jsonl \
  --report results/r66_r65_transfer_scale_20261206_r1/memory/independent_verification.json

/tmp/r65env/bin/python scripts/adjudicate_r66_scale.py \
  --metrics results/r66_r65_transfer_scale_20261206_r1/evaluation/metrics.json \
  --bootstrap results/r66_r65_transfer_scale_20261206_r1/evaluation/paired_bootstrap.json \
  --data-audit results/r66_r65_transfer_scale_20261206_r1/data_audit.json \
  --outcome-audit results/r66_r65_transfer_scale_20261206_r1/evaluation/independent_verification.json \
  --memory-audit results/r66_r65_transfer_scale_20261206_r1/memory/independent_verification.json \
  --memory results/r66_r65_transfer_scale_20261206_r1/memory/measurements.jsonl \
  --report results/r66_r65_transfer_scale_20261206_r1/evaluation/adjudication.json
```

Record exact host, Python, PyTorch/NumPy versions, one-thread FP32 CPU backend, clock/governor state, commands and SHA256 manifests.
