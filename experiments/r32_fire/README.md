# R32 FIRE multi-label HDC and transfer

Status: **TRAIN-ONLY TARGET AUDIT PASS; model NOT_RUN**. Read [`R32 protocol`](../../research/R32_FIRE_MULTILABEL_HDC_PLAN.md) first. The R31 aggregate profile motivated a separate multi-label task; no R32 model has been fit. Target table and independent replay are archived in [`R32 target audit`](../../results/fire_target_audit_20261205_r1/README.md).

The first allowed step is a text-free train-only target audit after committing the builder and independent verifier. It expands every ordered entity pair, including self-pairs, into a set of relation label indices. It stores only row indices, entity-array pair indices, label indices, normalized sentence fingerprints, and aggregate counts. It does not access dev/test or save input text. Source bytes/blob/SHA must match the pinned R31 manifest.

```bash
python experiments/r32_fire/target_audit.py --data /path/to/fire_train.json --out results/fire_target_audit_20261205_r1/train_targets.json
python scripts/verify_r32_fire_target_audit.py --data /path/to/fire_train.json --archive results/fire_target_audit_20261205_r1/train_targets.json --out results/fire_target_audit_20261205_r1/independent_audit.json
```

A successful target audit does not itself authorize model fitting. Preserve any target reconstruction mismatch; do not open dev/test until later model code, dependencies, split policy, and independent verifier are committed.

The text-free archive currently contains 69,019 ordered pairs from 2,117 train rows, including self-pairs and a multi-label pair. Sentence fingerprints form 2,116 groups to prevent duplicate-sentence leakage. The standalone synthetic semantics fixture checks self, multi-label, reverse-direction, and empty-label targets.

## Frozen train plus one-time dev stage

The train/dev payload sizes, Git blob IDs and SHA-256 values are in `source_manifest.json`; the dev hash was committed before parsing its payload. Install the exact Python 3.12 lock in an isolated environment. The runner pins/downloads the Apache-2.0 MiniLM assets from R18's immutable revision and verifies each artifact hash. It fits only on train and reads official dev once for frozen adequacy/primary-arm selection. It refuses train/dev sentence-fingerprint overlap. It never opens test.

```bash
python experiments/r32_fire/fit_dev.py \
  --train /path/to/fire_train.json \
  --dev /path/to/fire_dev.json \
  --model-dir /path/to/r18-minilm-pinned \
  --out results/fire_multilabel_hdc_dev_20261205_r1
python scripts/verify_r32_fire_dev.py \
  --train /path/to/fire_train.json \
  --dev /path/to/fire_dev.json \
  --model-dir /path/to/r18-minilm-pinned \
  --result-dir results/fire_multilabel_hdc_dev_20261205_r1 \
  --out results/fire_multilabel_hdc_dev_20261205_r1/independent_audit.json
```

Do not run this stage until the runner, verifier, lockfile, and source manifest are committed. Do not run either command with any test path. A dev output is not confirmatory and does not itself authorize test access; all selection and gates remain exactly as preregistered.

## Frozen H1-only test evaluator

Dev gates determine the test boundary. If the teacher is below 0.50 dev micro-F1, H2 is `NOT_RUN`; if the primary MLP does not converge or is below 0.50, H3 is `NOT_RUN`. Under the current frozen dev result both gates failed, so the one-time public test, if conducted, is **H1 A/B only**. `evaluate_h1_test.py` refuses test access until `test_sha256` is pinned and verifies train/dev/test group separation. The independent verifier recomputes all predictions and the 10,000-resample paired sentence-cluster interval (seed 3202512). Do not score D/C/E on test.

```bash
python experiments/r32_fire/evaluate_h1_test.py \
  --train /path/to/fire_train.json --dev /path/to/fire_dev.json \
  --test /path/to/fire_test.json --model-dir /path/to/r18-minilm-pinned \
  --result-dir results/fire_multilabel_hdc_dev_20261205_r1 \
  --out results/fire_multilabel_hdc_test_20261205_r1/test_result.json
python scripts/verify_r32_fire_h1_test.py \
  --train /path/to/fire_train.json --dev /path/to/fire_dev.json \
  --test /path/to/fire_test.json --model-dir /path/to/r18-minilm-pinned \
  --result-dir results/fire_multilabel_hdc_dev_20261205_r1 \
  --archive results/fire_multilabel_hdc_test_20261205_r1/test_result.json \
  --out results/fire_multilabel_hdc_test_20261205_r1/independent_audit.json
```

Run only after the dev artifacts and audit are committed, and after this test code, its verifier, and the test payload SHA-256 are committed. The test output is a single-use H1 confirmation; it does not establish absolute task adequacy, H2/H3, or project completion.
