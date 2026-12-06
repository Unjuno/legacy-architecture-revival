# R75 template registry draft v3 audit — r2

Status: **DRAFT / FAIL_DO_NOT_GENERATE**. This is a complete 28-lineage × 5-label registry draft. No examples were entity-rendered and no corpus, query, model, or evaluation data were generated.

Mechanical registry checks confirm 140 unique normalized template strings; 12/8/8 lineages; all five labels in each lineage; equal per-lineage label counts; split totals of 2,000 / 500 / 1,000 per label; correct source/target role metadata; correct placeholder surface order; and current hashes for the plan, amendments, source crosswalk, and audit specification. There are zero exact prior cue-string hits and no near-duplicate pairs at the registered review trigger. F forms now explicitly identify the target as an actual filler; C targets a filler type.

The validator returns `FAIL_DO_NOT_GENERATE` because the registry status is DRAFT and all 140 human reviews are pending. The inherited I/D/S/C wording originates in the previously rejected candidate, with four known cue phrases revised. The lexical report still finds 147 label-exclusive word types, so the prior shortcut concern remains unresolved. These diagnostics do not prove leakage or model performance.

The draft builder and fail-closed registry validator are reproducible. No successful freeze-gate pass has occurred.

Reproduce to a fresh path (both scripts refuse overwrites / no data generation):

```bash
python scripts/build_faustus_r75_registry_draft.py experiments/faustus_r75/template_registry_draft_v3_reproduction.json
python scripts/verify_faustus_r75_template_registry.py experiments/faustus_r75/template_registry_draft_v3_reproduction.json
```

The validator's nonzero exit is expected while the registry remains unreviewed.

Historical archive note: this draft is superseded and is preserved as a construction record. The latest audit and lexical diagnostic are in [R75 draft audit r5](../r75_template_registry_draft_audit_20261206_r5/README.md) and [train lexical audit r2](../r75_train_template_lexical_audit_20261206_r2/README.md). No data were generated.
