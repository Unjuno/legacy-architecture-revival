# R32 FIRE multi-label HDC

R32 is an oracle-entity-pair relation-set task. It enumerates all ordered pairs, including self-pairs; unannotated pairs have an empty label set. This is closed-world agreement with a single-annotator corpus, not a claim that unannotated relations are false. It does not evaluate entity detection or end-to-end extraction. Read the [R32 protocol](../../research/R32_FIRE_MULTILABEL_HDC_PLAN.md) and pinned [`source_manifest.json`](source_manifest.json) before using the data.

## Train target audit — PASS

The text-free train target table covers 69,019 ordered pairs from 2,117 rows. Independent reconstruction matched every target and all 2,116 sentence groups. A synthetic fixture covers self-pairs, multi-label pairs, reversed direction, and empty labels. No source sentence text is archived. See [target audit result](../../results/fire_target_audit_20261205_r1/README.md).

## R1 model attempt — invalid and preserved

The first train+dev model attempt is **INVALID_RUN_PRESERVED**. Its input builder inserted entity span closing markers one token early. Independent replay caught the mismatch at lexical prototype A. All R1 representations, dev metrics, thresholds, and H2/H3 gate decisions are excluded. Official dev was opened during this invalid attempt and is now closed to model selection. R1 raw outputs, the exact manifest snapshot, failure reason, and checksums are preserved in [R1 archive](../../results/fire_multilabel_hdc_dev_20261205_r1/README.md). R1 outputs must not inform corrected thresholds or model choice. The corrected `fit_dev.py` helper now uses the exclusive span end correctly, but R2 will not access dev.

## R2 corrected train-only H1

R2 compares only A (lexical input) and B (MiniLM contextual input) with the same HDC mechanism. It fits full-train prototypes and selects thresholds using five sentence-hash-grouped OOF folds. It does not fit a teacher/soft student or MLP and does not read dev. Train and test source hashes plus the exact MiniLM revision are pinned. Code and independent verifier must be committed before this run.

```bash
python experiments/r32_fire/fit_h1_train.py \
  --train /path/to/fire_train.json \
  --model-dir /path/to/r18-minilm-pinned \
  --out results/fire_multilabel_hdc_train_20261205_r2
python scripts/verify_r32_h1_train.py \
  --train /path/to/fire_train.json \
  --model-dir /path/to/r18-minilm-pinned \
  --result-dir results/fire_multilabel_hdc_train_20261205_r2 \
  --out results/fire_multilabel_hdc_train_20261205_r2/independent_audit.json
```

The pinned Python 3.12 environment is specified by [`requirements-lock.txt`](requirements-lock.txt). The MiniLM assets are Apache-2.0 and checked against R18's immutable artifact manifest. No source sentence text is saved.

## One-time H1 public test

Test SHA-256 is committed in `source_manifest.json` before parsing. After the R2 independent train replay passes and the complete R2 archive is committed, evaluate only A vs B on test. H2/H3 stay `NOT_RUN`; R1 dev decisions are invalid and dev cannot be reused. The test runner checks train/dev/test sentence-group separation; dev is used only for a group-fingerprint overlap check, not model fitting or metric selection. The independent verifier recomputes predictions and the frozen 10,000-draw paired sentence-cluster bootstrap (seed `3202512`).

```bash
python experiments/r32_fire/evaluate_h1_test.py \
  --train /path/to/fire_train.json --dev /path/to/fire_dev.json \
  --test /path/to/fire_test.json --model-dir /path/to/r18-minilm-pinned \
  --result-dir results/fire_multilabel_hdc_train_20261205_r2 \
  --out results/fire_multilabel_hdc_test_20261205_r2/test_result.json
python scripts/verify_r32_fire_h1_test.py \
  --train /path/to/fire_train.json --dev /path/to/fire_dev.json \
  --test /path/to/fire_test.json --model-dir /path/to/r18-minilm-pinned \
  --result-dir results/fire_multilabel_hdc_train_20261205_r2 \
  --archive results/fire_multilabel_hdc_test_20261205_r2/test_result.json \
  --out results/fire_multilabel_hdc_test_20261205_r2/independent_audit.json
```

A positive H1 result would show only a relative representation gain in this oracle-pair setup. It would not establish useful absolute performance, attention-free H2, H3, historical failure causation, or completion of the research program.

R2's one-time public-test H1 comparison is complete and independently replayed. A is 0.982% micro-F1, B is 3.261%, and B−A is +2.279 pp (95% sentence-cluster bootstrap CI +2.033 to +2.546); see [test report](../../results/fire_multilabel_hdc_test_20261205_r2/README.md). H1 passes as a relative representation effect, while absolute task performance is inadequate. H2/H3 were not run. Do not reopen this test for tuning.
