# R75 registry validator fail-closed check — r1

Status: **EXPECTED FAIL / DO NOT GENERATE**. The new validator was run against the preserved first registry candidate, which is explicitly rejected and uses the obsolete candidate schema. It returned `FAIL_DO_NOT_GENERATE`, as required. This checks fail-closed behavior on a known-invalid artifact; it does not demonstrate that the validator accepts a valid registry or verify template semantics.

The report lists schema/status/split-count failures and records the validator and registered source-document hashes. No data or model outputs were created.

Reproduce:

```bash
python scripts/verify_faustus_r75_template_registry.py experiments/faustus_r75/template_manifest_candidate_v1.json
```

Exit status 1 is expected for this rejected candidate.
