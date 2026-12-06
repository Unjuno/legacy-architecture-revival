# R75 template registry draft v7 audit — r6

Status: **DRAFT / FAIL_DO_NOT_GENERATE**. This is the canonical draft rebuilt with the repository's current role-aware audit specification included in its source-hash bindings. Its validator passes all registry shape, row allocation, split, source/target role, surface order, prior-cue, near-duplicate, and bound-document checks. The only registry error is the expected status `DRAFT_REVIEW_REQUIRED`; all 140 sentence-level semantic reviews are pending. Therefore, this is not approved for data generation.

There are 147 label-exclusive word types. The train-only grouped diagnostic on 60 training template strings scores 90.0% word-unigram TF-IDF and 93.3% character 3–5gram TF-IDF accuracy. This design diagnostic supports concern that the authored wording carries learnable label cues. It does not evaluate H1, MiniLM, natural text, validation, or confirmation. No entity-rendered examples, corpus rows, model outputs, or evaluation rows exist.

The prior v6 artifact is preserved. It carries a source-spec hash from the earlier audit specification revision and is superseded as the canonical reproducible draft by v7. No preregistered thresholds or sample totals were changed.

Reproduce to fresh paths:

```bash
python scripts/build_faustus_r75_registry_draft.py experiments/faustus_r75/template_registry_draft_v7_reproduction.json
python scripts/verify_faustus_r75_template_registry.py experiments/faustus_r75/template_registry_draft_v7_reproduction.json
python scripts/audit_faustus_r75_train_lexical_baseline.py experiments/faustus_r75/template_registry_draft_v7_reproduction.json
```

The registry validator exits nonzero while human review is pending.
