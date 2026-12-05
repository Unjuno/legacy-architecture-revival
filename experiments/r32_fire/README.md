# R32 FIRE multi-label HDC and transfer

Status: **PREREGISTERED; target-construction code not yet committed or run**. Read [`R32 protocol`](../../research/R32_FIRE_MULTILABEL_HDC_PLAN.md) first. The R31 aggregate profile motivated a separate multi-label task; no R32 model has been fit.

The first allowed step is a text-free train-only target audit after committing the builder and independent verifier. It expands every ordered entity pair, including self-pairs, into a set of relation label indices. It stores only row indices, entity-array pair indices, label indices, normalized sentence fingerprints, and aggregate counts. It does not access dev/test or save input text. Source bytes/blob/SHA must match the pinned R31 manifest.

```bash
python experiments/r32_fire/target_audit.py --data /path/to/fire_train.json --out results/fire_target_audit_20261205_r1/train_targets.json
python scripts/verify_r32_fire_target_audit.py --data /path/to/fire_train.json --archive results/fire_target_audit_20261205_r1/train_targets.json --out results/fire_target_audit_20261205_r1/independent_audit.json
```

A successful target audit does not itself authorize model fitting. Preserve any target reconstruction mismatch; do not open dev/test until later model code, dependencies, split policy, and independent verifier are committed.
