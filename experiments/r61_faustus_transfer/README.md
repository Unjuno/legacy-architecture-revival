# R61 fresh FAUSTUS-style relation transfer

R61 is registered in [the research protocol](../../research/R61_FAUSTUS_R18_LIGHTWEIGHT_TRANSFER_PLAN.md). It separates H1, H2 and H3. The new relation templates are frozen in `template_manifest_v1.json`; exact normalized overlap with the R18 and R19 template manifests is zero. Confirmation examples and outcomes remain unopened until a matching development gate and confirmation scorer are frozen.

## Frozen groups

- H1: MiniLM relation features plus fixed typed-path execution versus the exact-cue parser.
- H2: the full MiniLM text-to-answer teacher versus its attention-free sparse soft-label student; direct sparse supervision is a control.
- H3: classical typed-path inference versus a four-layer R-GCN on identical gold typed graph/query inputs.

All groups use the same direction and query specification. H3 excludes text extraction by design to isolate execution. The task remains project-generated and does not support real-world or general FAUSTUS claims.

## Development-only run order

The repository includes a template overlap audit, stage-gated generator, independent data verifier, separate H2/H3 development runners, and independent prediction replay verifiers. First create only train/development data:

```bash
python scripts/audit_r61_templates.py --output results/r61_faustus_transfer_20261205_r1/template_audit.json
python experiments/r61_faustus_transfer/generate_data.py --stage development --out results/r61_faustus_transfer_20261205_r1/data
python scripts/verify_r61_data.py --input-dir results/r61_faustus_transfer_20261205_r1/data --stage development --output results/r61_faustus_transfer_20261205_r1/data_audit_dev.json
```

Commit the generated train/development files and audit before model runs. Then run each screen from a clean registered commit:

```bash
/tmp/legacy_r18_venv/bin/python experiments/r61_faustus_transfer/h2_dev.py \
  --data-dir results/r61_faustus_transfer_20261205_r1/data \
  --model-dir /tmp/legacy_r18_minilm_model \
  --out results/r61_faustus_transfer_20261205_r1/h2_dev_attempt_002 \
  --feature-cache /tmp/r61_h2_features_r1 \
  --registered-commit <COMMIT>
/tmp/legacy_r18_venv/bin/python scripts/verify_r61_h2_dev.py \
  --data-dir results/r61_faustus_transfer_20261205_r1/data \
  --model-dir /tmp/legacy_r18_minilm_model \
  --run results/r61_faustus_transfer_20261205_r1/h2_dev_attempt_002 \
  --output results/r61_faustus_transfer_20261205_r1/h2_dev_attempt_002/independent_audit.json

.venv-r7/bin/python experiments/r61_faustus_transfer/h3_dev.py \
  --data-dir results/r61_faustus_transfer_20261205_r1/data \
  --out results/r61_faustus_transfer_20261205_r1/h3_dev \
  --registered-commit <COMMIT>
.venv-r7/bin/python scripts/verify_r61_h3_dev.py \
  --data-dir results/r61_faustus_transfer_20261205_r1/data \
  --run results/r61_faustus_transfer_20261205_r1/h3_dev \
  --output results/r61_faustus_transfer_20261205_r1/h3_dev/independent_audit.json
```

H2 uses the pinned R18 `requirements-lock.txt` environment and exact model revision/hash. H3 uses the CPU PyTorch 2.6.0 environment documented by the R26 lock. No online teacher call is made. After both independent audits pass, create separate gates with `scripts/prepare_r61_dev_gate.py`; confirmatory examples are generated only if at least one hypothesis passes its complete gate. Their scorer must be committed before confirmation data are created.


The first H2 attempt stopped on a reporting-code `NameError` after feature extraction and initial model fitting; it produced no metrics. It is archived as `results/r61_faustus_transfer_20261205_r1/h2_dev_attempt_001/`. The corrected runner records soft-label fit time and writes an integrity-bound feature cache outside the repository so an interrupted fit can resume without repeating MiniLM extraction.

## Confirmation scorers (frozen before data generation)

The audited development gate authorizes H1/H3 only; H2 is false. H2's sparse student is not advanced. The H1 scorer uses template ID 8 for exact-cue A, the three frozen train-fitted MiniLM relation heads for B, and gold typed edges for O. H3 has isolated batch-one workers for `classical` and `rgcn`, plus a fixed seed-cluster analysis script and independent prediction verifiers. See the confirmation lock in `research/R61_FAUSTUS_R18_LIGHTWEIGHT_TRANSFER_PLAN.md`.

After committing all scorer/verifier code and `results/r61_faustus_transfer_20261205_r1/dev_gate.json`, generate confirmation once:

```bash
python experiments/r61_faustus_transfer/generate_data.py \
  --stage confirmation \
  --out results/r61_faustus_transfer_20261205_r1/data \
  --dev-gate results/r61_faustus_transfer_20261205_r1/dev_gate.json
python scripts/verify_r61_data.py \
  --input-dir results/r61_faustus_transfer_20261205_r1/data \
  --stage confirmation \
  --output results/r61_faustus_transfer_20261205_r1/data_audit_confirmation.json
```

Commit the sealed data and audit before scoring. Use the resulting commit hash for both runners. `h1_confirm.py` runs in `/tmp/legacy_r18_venv`; H3 workers and analysis use `.venv-r7` / system Python as needed. H3 worker command pattern:

```bash
.venv-r7/bin/python experiments/r61_faustus_transfer/h3_confirm.py \
  --method classical --data-dir results/r61_faustus_transfer_20261205_r1/data \
  --checkpoints results/r61_faustus_transfer_20261205_r1/h3_dev_attempt_001 \
  --gate results/r61_faustus_transfer_20261205_r1/dev_gate.json \
  --out results/r61_faustus_transfer_20261205_r1/h3_confirmation/classical \
  --registered-commit <SEALED_DATA_COMMIT>
```

Run the same command with `--method rgcn` and a separate output path. Analyze raw timing rows only with `scripts/analyze_r61_h3_confirmation.py`; verify predictions using the registered independent verifier scripts. Do not tune after seeing confirmation outcomes.
