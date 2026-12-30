# R75 registry validator audit — r6 after Amendment 003 and spec update

Status: **EXPECTED FAIL / HISTORICAL DRAFT NOT RE-REGISTERED**. The preserved v7 draft is checked under the registry audit specification updated to require Amendment 003. Its status remains `DRAFT_REVIEW_REQUIRED`, all 140 semantic reviews remain pending, and its hash bindings predate both Amendment 003 and this current specification. It is not a registry for the amended study and is not approved for data generation.

This is a metadata/source-binding audit only. It does not generate examples, validate sentence meanings, or evaluate any hypothesis. Earlier v7 files and audits are preserved unchanged; this is a new post-amendment/specification record.

Reproduce:

```bash
python scripts/verify_faustus_r75_template_registry.py experiments/faustus_r75/template_registry_draft_v7.json
```

The nonzero exit is expected while the historical registry remains a draft and its registered-document bindings are stale.
