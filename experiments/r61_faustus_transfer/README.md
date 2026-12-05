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
