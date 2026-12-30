# R75 template registry draft v4 audit — r3

Status: **DRAFT / FAIL_DO_NOT_GENERATE**. Draft v4 rebinds source hashes after the audit specification was updated. It contains 28 lineages × 5 labels (140 unique normalized forms), split 12/8/8. Mechanical checks confirm exact per-label row totals (2,000 train / 500 validation / 1,000 confirmation), shared high-count lineage assignments, C/F/I/D/S role metadata, source/target surface order, and current source-document hashes. There are zero registered prior cue substring hits and zero near-duplicate pairs at the human-review trigger.

The validator's only structural error is that the registry is deliberately marked DRAFT rather than FROZEN. It reports all 140 human reviews pending. The label-cue diagnostic reports 147 label-exclusive word types; these forms for I/D/S/C were inherited from the rejected candidate, so lexical shortcut concerns remain. F forms were rewritten to target actual filler objects. No sentence was entity-rendered and no train/validation/confirmation rows or model outputs exist.

The result is not a semantic review pass or model result. Human review and a decision about the label-cue risk are required before freeze/data generation.

Reproduce to a fresh path:

```bash
python scripts/build_faustus_r75_registry_draft.py experiments/faustus_r75/template_registry_draft_v4_reproduction.json
python scripts/verify_faustus_r75_template_registry.py experiments/faustus_r75/template_registry_draft_v4_reproduction.json
```

The validator's nonzero exit is expected for the current DRAFT registry.

Historical archive note: this draft is superseded and is preserved as a construction record. The latest audit and lexical diagnostic are in [R75 draft audit r5](../r75_template_registry_draft_audit_20261206_r5/README.md) and [train lexical audit r2](../r75_train_template_lexical_audit_20261206_r2/README.md). No data were generated.
