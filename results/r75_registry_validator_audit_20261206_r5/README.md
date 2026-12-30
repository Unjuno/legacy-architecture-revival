# R75 registry validator audit — r5 after Amendment 003

Status: **EXPECTED FAIL / HISTORICAL DRAFT NOT RE-REGISTERED**. After Amendment 003 was added to the required registry bindings, the preserved v7 draft is checked under the current validator. Its status remains `DRAFT_REVIEW_REQUIRED`, all 140 semantic reviews remain pending, and it does not bind Amendment 003. It is therefore not a registry for the amended study and is not approved for data generation.

This is a metadata/source-binding check only. It does not generate examples, validate sentence meanings, or evaluate any hypothesis. The v7 file and previous r6 audit are preserved unchanged; this is a new post-amendment record.

Reproduce:

```bash
python scripts/verify_faustus_r75_template_registry.py experiments/faustus_r75/template_registry_draft_v7.json
```

The nonzero exit is expected. It reports the deliberately non-frozen status and the missing Amendment 003 binding.
