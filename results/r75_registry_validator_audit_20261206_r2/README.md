# R75 registry validator fail-closed check — r2

Status: **EXPECTED FAIL / DO NOT GENERATE**. The validator now checks the preregistered roles, exact split/row-count profile, hash bindings to registered source documents, human review records, old cue overlap, and near-duplicate adjudication. Run against the preserved rejected first candidate; it fails because that artifact is rejected and predates the accepted registry schema. This only confirms refusal of a known-invalid registry, not successful validation of a complete registry or natural-language semantics.

The report contains the validator and source-document hashes. No corpus rows, models, or evaluation inputs were created.

Reproduce (exit code 1 is expected):

```bash
python scripts/verify_faustus_r75_template_registry.py experiments/faustus_r75/template_manifest_candidate_v1.json
```
