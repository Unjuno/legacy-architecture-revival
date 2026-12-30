# R75 registry validator audit — r7 after Amendment 004

Status: **EXPECTED FAIL / HISTORICAL DRAFT NOT RE-REGISTERED**. The preserved v7 draft is checked against the current specification, which binds Amendments 001–004. V7 still has draft status, all 140 semantic reviews pending, and source hashes that predate Amendments 003/004 and current spec revisions. It is not eligible for data generation.

This metadata audit creates no corpus rows and makes no model or language-performance claim. Earlier v7 artifacts and audit runs remain unchanged.

Reproduce:

```bash
python scripts/verify_faustus_r75_template_registry.py experiments/faustus_r75/template_registry_draft_v7.json
```

Nonzero exit is expected for the obsolete draft.
