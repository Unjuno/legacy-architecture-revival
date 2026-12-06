# R75 template registry draft v6 audit — r5

Status: **DRAFT / FAIL_DO_NOT_GENERATE**. Draft v6 binds the audit specification version in force when it was created; subsequent dated results are recorded in this archive, outside the hash-bound specification. It contains 28 lineages × 5 labels (140 unique normalized forms), split 12/8/8. Mechanical checks confirm per-label totals of 2,000 / 500 / 1,000, equal row allocation within each lineage, role metadata, placeholder surface order, source citations, and current document hashes. Prior cue substring hits and near-duplicate pairs are zero.

The validator reports one structural error: the status is deliberately DRAFT rather than frozen. All 140 human semantic reviews remain pending. The I/D/S/C sentences were inherited from the rejected candidate (with four known cue phrases reworded), and the lexical concern remains: 147 label-exclusive word types. No entity-rendered examples or data/model/evaluation rows exist.

The train-only lexical diagnostic was rerun on the same exact template text under the v6 registry hash. It remains a separate design diagnostic, not model performance. No preregistered metric threshold was changed. The specification records protocol criteria only; this dated result record is intentionally kept outside the hash-bound specification.

Reproduce to fresh output paths:

```bash
python scripts/build_faustus_r75_registry_draft.py experiments/faustus_r75/template_registry_draft_v6_reproduction.json
python scripts/verify_faustus_r75_template_registry.py experiments/faustus_r75/template_registry_draft_v6_reproduction.json
python scripts/audit_faustus_r75_train_lexical_baseline.py experiments/faustus_r75/template_registry_draft_v6_reproduction.json
```

A nonzero validator exit is expected while human review is pending.
