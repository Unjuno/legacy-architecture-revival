# R75 template registry draft v5 audit — r4

Status: **DRAFT / FAIL_DO_NOT_GENERATE**. This is the current role-aware registry draft, with the audit-spec hash rebound after the status update. It contains 28 lineages × 5 labels (140 unique normalized forms), split 12/8/8. Mechanical checks confirm row totals of 2,000 / 500 / 1,000 per label, identical high-count lineage sets across labels, role metadata, surface argument order, and current hashes for the registered plan, amendments, source crosswalk, and audit specification.

There are zero prior cue-string hits and zero near-duplicate pairs at the review trigger. All 140 human semantic reviews remain pending, so the fail-closed validator returns `FAIL_DO_NOT_GENERATE`. The I/D/S/C wording was inherited from the rejected candidate (four old cue phrases were edited); 147 label-exclusive word types remain, so the lexical-cue concern is unresolved. F forms were rewritten to use the actual filler object as target. No sentences were entity-rendered and no data or model outputs were generated.

This is not an accepted registry or benchmark result. A human reviewer must review the full forms, and the lexical cue distribution must be assessed before data generation.

Reproduce to a fresh path:

```bash
python scripts/build_faustus_r75_registry_draft.py experiments/faustus_r75/template_registry_draft_v5_reproduction.json
python scripts/verify_faustus_r75_template_registry.py experiments/faustus_r75/template_registry_draft_v5_reproduction.json
```

The validator's nonzero exit is expected for a draft with pending review.

Historical archive note: this draft is superseded and is preserved as a construction record. The latest audit and lexical diagnostic are in [R75 draft audit r5](../r75_template_registry_draft_audit_20261206_r5/README.md) and [train lexical audit r2](../r75_train_template_lexical_audit_20261206_r2/README.md). No data were generated.
