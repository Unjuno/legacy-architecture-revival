# R70 execution guide

R70 is a preregistered new-program replication of the R69 query-density condition. It compares two independent claims: H2 transfers each fitted R-GCN teacher into a compiled marker-passing table; H3 compares that table with a directly fitted small path-feature MLP. R70 remains limited to the synthetic nonrecursive one-step relation-composition task.

## Frozen sources and split policy

The source/configuration freeze is recorded in `R70_SOURCE_SHA256SUMS.txt` and the paired commit. The three program seeds are 6803, 6827 and 6841; the [seed-exclusion audit](R70_PROGRAM_SEED_EXCLUSION_AUDIT.md) records the manifest and Git-history checks. R70 uses no external dataset. The rule table appears only in the generated training directory as an audit-only file; fitting and serving commands receive only the JSONL split and learned artifacts.

Generate the 6,000-cluster fit set and the separate 1,200-cluster source-fit development set once per program. The latter is needed for the frozen teacher early-stopping rule and model adequacy; it is separate from the registered Q=128/256 query-density workloads.

If a generator invocation fails, it leaves a timestamped `attempts/attempt_*.json` record under that output directory. Preserve that directory and use a new attempt-specific output path for any later rerun; never replace a failed attempt record.

```bash
python experiments/r70_new_program/generate.py --stage train --program-seed 6803 --output results/r70_new_program_20261206_r1/train/program_6803
python scripts/audit_r70_data.py --stage train --program-seed 6803 --data results/r70_new_program_20261206_r1/train/program_6803/program_6803_train.jsonl --manifest results/r70_new_program_20261206_r1/train/program_6803/manifest.json --report results/r70_new_program_20261206_r1/train/program_6803/audit.json
python experiments/r70_new_program/generate.py --stage fit_development --program-seed 6803 --output results/r70_new_program_20261206_r1/fit_development/program_6803
python scripts/audit_r70_data.py --stage fit_development --program-seed 6803 --data results/r70_new_program_20261206_r1/fit_development/program_6803/program_6803_fit_development.jsonl --manifest results/r70_new_program_20261206_r1/fit_development/program_6803/manifest.json --report results/r70_new_program_20261206_r1/fit_development/program_6803/audit.json
```

Repeat with 6827 and 6841. Fit the frozen teacher and MLP on each program's train file; the teacher's program-specific config is generated beside that file.

For program 6803, the frozen fit commands are:

```bash
python experiments/r67_multi_program/train_teacher_v1.py --train results/r70_new_program_20261206_r1/train/program_6803/program_6803_train.jsonl --development results/r70_new_program_20261206_r1/fit_development/program_6803/program_6803_fit_development.jsonl --config results/r70_new_program_20261206_r1/train/program_6803/teacher_config.json --output results/r70_new_program_20261206_r1/train/program_6803/teacher
python experiments/r68_classical_mlp/train_mlp.py --train results/r70_new_program_20261206_r1/train/program_6803/program_6803_train.jsonl --development results/r70_new_program_20261206_r1/fit_development/program_6803/program_6803_fit_development.jsonl --config experiments/r70_new_program/config.json --output results/r70_new_program_20261206_r1/train/program_6803/mlp
```

Repeat the same paths with `program_6827` and `program_6841`.

After each teacher fit, compile and audit its per-program marker table. For program 6803:

```bash
python scripts/extract_r67_rules_v1.py --teacher-dir results/r70_new_program_20261206_r1/train/program_6803/teacher --config results/r70_new_program_20261206_r1/train/program_6803/teacher_config.json --output results/r70_new_program_20261206_r1/train/program_6803/extraction
python scripts/audit_r70_extraction.py --program-dir results/r70_new_program_20261206_r1/train/program_6803 --teacher-dir results/r70_new_program_20261206_r1/train/program_6803/teacher --config results/r70_new_program_20261206_r1/train/program_6803/teacher_config.json --extraction results/r70_new_program_20261206_r1/train/program_6803/extraction/extracted_rules.json --runtime-table-dir results/r70_new_program_20261206_r1/train/program_6803/extraction/runtime_tables --program-seed 6803 --report results/r70_new_program_20261206_r1/train/program_6803/extraction_audit.json
```

The R70 config preserves R67/R68 architecture, optimizer and seed choices. Use the audited R70 source-fit development file for teacher early stopping and adequacy only; it cannot be used as a query-density evaluation or confirmation set. Once training artifacts are frozen, compile rules from 16 probes with `scripts/extract_r67_rules_v1.py` and independently check the table using `scripts/audit_r70_extraction.py`.

## Query-density development

For each program, generate Q=128 and Q=256 development files in separate empty output directories. The generator replays the PCG64 stream from Q=128 when Q=256 is requested, so the registered ascending workload sequence is stable. Audit each file with `scripts/audit_r70_data.py`, capture the host once with `scripts/record_r70_environment.py`, then score `scripts/evaluate_r70.py`. The evaluator measures JSON parsing, graph/query conversion, route execution and answers; checkpoint/table loading is timed separately. It writes per-query predictions in one file per model seed to keep each raw file within common Git host limits, and records per-request timing samples. Run `scripts/bootstrap_r70.py` per Q, then `scripts/gate_r70_development.py` for each program using both Q bootstrap reports.

Example evaluation commands for program 6803, Q=128 (repeat for Q=256 and the other two programs):

```bash
python experiments/r70_new_program/generate.py --stage development --program-seed 6803 --query-count 128 --output results/r70_new_program_20261206_r1/development/program_6803_q128
python scripts/audit_r70_data.py --stage development --program-seed 6803 --query-count 128 --data results/r70_new_program_20261206_r1/development/program_6803_q128/program_6803_development_q128.jsonl --manifest results/r70_new_program_20261206_r1/development/program_6803_q128/manifest.json --report results/r70_new_program_20261206_r1/development/program_6803_q128/audit.json
python scripts/record_r70_environment.py --output results/r70_new_program_20261206_r1/environment.json
python scripts/evaluate_r70.py --data results/r70_new_program_20261206_r1/development/program_6803_q128/program_6803_development_q128.jsonl --split development --data-audit results/r70_new_program_20261206_r1/development/program_6803_q128/audit.json --extraction-audit results/r70_new_program_20261206_r1/train/program_6803/extraction_audit.json --environment results/r70_new_program_20261206_r1/environment.json --program-seed 6803 --teacher-dir results/r70_new_program_20261206_r1/train/program_6803/teacher --mlp-dir results/r70_new_program_20261206_r1/train/program_6803/mlp --extraction results/r70_new_program_20261206_r1/train/program_6803/extraction/extracted_rules.json --runtime-table-dir results/r70_new_program_20261206_r1/train/program_6803/extraction/runtime_tables --config experiments/r70_new_program/config.json --teacher-config results/r70_new_program_20261206_r1/train/program_6803/teacher_config.json --output results/r70_new_program_20261206_r1/development_evaluation/program_6803_q128/metrics.json
python scripts/bootstrap_r70.py --program-seed 6803 --query-count 128 --metrics results/r70_new_program_20261206_r1/development_evaluation/program_6803_q128/metrics.json --predictions results/r70_new_program_20261206_r1/development_evaluation/program_6803_q128 --output results/r70_new_program_20261206_r1/development_evaluation/program_6803_q128/bootstrap.json
python scripts/gate_r70_development.py --program-seed 6803 --metrics results/r70_new_program_20261206_r1/development_evaluation/program_6803_q128/metrics.json --extraction-audit results/r70_new_program_20261206_r1/train/program_6803/extraction_audit.json --bootstrap-q128 results/r70_new_program_20261206_r1/development_evaluation/program_6803_q128/bootstrap.json --bootstrap-q256 results/r70_new_program_20261206_r1/development_evaluation/program_6803_q256/bootstrap.json --report results/r70_new_program_20261206_r1/development_evaluation/program_6803/development_gate.json
```

The development gate is only for adequacy: every teacher seed must reach 95%, every compiled marker seed 99%, and every MLP seed 95% at both query counts. H2 and H3 eligibility are recorded independently. Development timing and retention estimates remain descriptive; they do not replace confirmation criteria.

## Confirmation and adjudication

Generate confirmation only for comparisons whose development gates pass. Freeze and commit all eligible generated confirmation files and audit reports before the first confirmation score. Score each file once with `scripts/evaluate_r70.py`; then run `scripts/bootstrap_r70.py` and route-specific isolated-memory workers from `scripts/profile_r70_memory.py`. The marker memory worker imports neither Torch nor NumPy. `scripts/adjudicate_r70_confirmation.py` applies quality, paired latency-CI, artifact-size and peak-RSS gates independently to H2 and H3. `scripts/adjudicate_r70_family.py` requires all 3 program × 3 model-seed cells for each per-Q family pass.

For each bootstrap cell, accuracy draws resample paired graph clusters (10,000 draws); latency draws resample graph clusters after averaging the three alternating-order full-path request timings. Seeds follow the R70 preregistered formula in `config.json`. Use `scripts/replay_r70.py` to recompute route predictions, accuracy, timing summaries and both sets of bootstrap intervals from frozen inputs. Keep environment, predictions, raw timings, model/table hashes, fitting costs, failed attempts and all negative results. Speed comparisons are valid only within this one CPU/backend configuration; energy is unmeasured.

## Registration-time execution checklist (archived)

The following pre-execution requirements were completed before R70 data generation and confirmation scoring: commit the code/config/source freeze, verify its SHA256 manifest, and require the per-program development gate before generating each eligible confirmation. The preregistered study is complete and its outcomes are archived in [R70 report](../results/r70_new_program_20261206_r1/REPORT.md). The overall research goal remains active.

### Confirmation adjudicator correction (2026-12-06)

The first `program_6803_q128/adjudication.json` used seed-41 isolated-RSS reports for all three model seeds because the adjudicator accepted only one memory report per route. This was a reporting/adjudication implementation defect; it did not alter confirmation inputs, predictions, latency samples, or model artifacts. The corrected adjudicator reads each route's `memory_{route}_seed{seed}.json`, validates route/program/seed/data identity, and applies the same preregistered resource gates to the matching seed. All affected cell reports must be regenerated from already-scored metrics, bootstrap outputs and the nine archived RSS reports. No confirmation input may be rescored for this correction. The original incorrect adjudication is retained in Git history; the replacement JSON is a derived correction and is identified by the corrected code commit.

### Family adjudicator correction (2026-12-06)

The initial family-adjudicator interface incorrectly required nine report files even though each corrected per-program report already contains all three model-seed cells. A first invocation reused the three program reports three times; the script correctly rejected it for duplicate cells. That failed aggregate is preserved as `family_q128_invalid_duplicate_inputs.json`. The interface now accepts exactly the three program reports, then enforces the nine unique program×model-seed cells. No per-cell scores or gates changed.
