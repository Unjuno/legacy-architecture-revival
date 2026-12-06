# R66b R65 transfer scale screen

**Status: SCALE_SCREEN_PASS (18/18 frozen seed-size cells); all independent data, outcome, and RSS audits PASS.** Protocol/code commit `cffb6ac` preceded data generation; fresh data and audit were committed before scoring (`3883cee`). R66b holds the hidden rule program fixed at the R65 teacher's seed 6530, uses fresh graph/data seed 8666 and entity namespace `r66bscale_`, and enforces an exact output-row/uniqueness guard. The pre-data program-match check independently reconstructed seed 6530 and matched all three R65 extracted tables. The corpus has 600 clusters / 4,800 queries / 201,600 unique entities; independent data audit passes with zero errors and confirms no entity overlap with R65 train/dev/confirmation. The fixed-route evaluation produced exactly 14,400 unique prediction rows; the registered stratified bootstrap completed; independent replay now passes all 600 clusters / 14,400 rows with zero errors, including all saved bootstrap draws. The first verifier attempt's failure is preserved under [`verification_attempt_001/`](evaluation/verification_attempt_001/) and corrected in [amendment 001](../../research/R66B_EXECUTION_AMENDMENT_001.md). The first isolated RSS command recorded one teacher diagnostic then stopped on the student route's import path before any student measurement; partial output is preserved under `memory/attempt_001/`. [Amendment 002](../../research/R66B_EXECUTION_AMENDMENT_002.md) records the diagnostic-only profiler path correction. Six fresh workers passed coverage/hash audit; adjudication and full summary are in [REPORT.md](REPORT.md). Amendments 003–004 preserve two adjudicator implementation failures and their output-only corrections.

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

## Adjudicated outcome

**Scale screen PASS.** The frozen adjudicator found all 18 seed-size cells met their registered gates. Across N=32–1,024 and three teacher seeds, the rule table scored 100% accuracy, teacher accuracy was 99.625–100%, paired cluster-bootstrap teacher-minus-student 95% intervals ranged from [-0.875, 0.000] percentage points, and complete-request throughput ratio was 3.79–12.02× (median 7.46×). At N=1,024 isolated peak RSS averaged 238,476 KiB for teacher and 12,288 KiB for table, including startup/artifact loading. Teacher checkpoints total 530,469 bytes; rule JSON is 12,080 bytes; inherited teacher training took 701.61 s; extraction time and energy were not measured.

Data, outcome replay, and RSS audits passed. Hardware/software record: Linux x86_64 under KVM on AMD EPYC 9V74 80-Core Processor (5 visible vCPUs), Python 3.12.14, PyTorch 2.6.0+cpu, NumPy 2.3.5, FP32, one thread, batch size 1; cpufreq governor/current frequency unavailable. This is a single synthetic one-step program and same-host CPU comparison; no MLP baseline or natural-language extraction was tested. It is a narrow scale/H2 transfer result, not H1, H3, or historical-cause evidence. See [full report](REPORT.md) and frozen [adjudication](evaluation/adjudication.json).
