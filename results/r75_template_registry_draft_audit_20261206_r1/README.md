# R75 template registry draft v2 audit — r1

Status: **DRAFT / FAIL_DO_NOT_GENERATE**. This is the first full 28-lineage × 5-label machine-readable draft, not a frozen registry. No sentences were entity-rendered; no corpus rows, graph queries, model outputs, or evaluation records were generated.

The draft was assembled from the rejected candidate's I/D/S/C form lists, with four known old cue phrases reworded, and a new set of 28 F forms that map the slot to an actual filler object. This provenance is explicit in the builder and registry. Therefore the earlier lexical-bias concerns remain open; the audit reports 146 label-exclusive token types. It found zero registered prior cue substring hits and 140 unique normalized template strings.

Structural checks show 28 lineages partitioned 12/8/8, all five labels in every lineage, and registered per-label totals of 2,000/500/1,000 for train/validation/confirmation. Role metadata, source hashes, surface argument orders, and lineage row balancing pass. The freeze gate still fails because all 140 human semantic reviews are pending and `L018/F` vs `L020/F` triggers the predeclared ≥0.90 near-duplicate review (0.9209). This pair needs a human `DISTINCT` adjudication with rationale or one form must be revised. The registry status is deliberately DRAFT.

These are registry-construction diagnostics only. The 146-token count does not itself prove label leakage, but it keeps the earlier concern unresolved. No model or benchmark performance can be inferred.

Reproduce the draft and audit (build to a fresh path because the builder refuses overwrite):

```bash
python scripts/build_faustus_r75_registry_draft.py experiments/faustus_r75/template_registry_draft_v2_reproduction.json
python scripts/verify_faustus_r75_template_registry.py experiments/faustus_r75/template_registry_draft_v2_reproduction.json
```

The validator's nonzero exit is expected: this draft is not approved for generation.

Historical archive note: this draft is superseded and is preserved as a construction record. The latest audit and lexical diagnostic are in [R75 draft audit r5](../r75_template_registry_draft_audit_20261206_r5/README.md) and [train lexical audit r2](../r75_train_template_lexical_audit_20261206_r2/README.md). No data were generated.
