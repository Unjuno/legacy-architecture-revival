# R75 registry validator fail-closed check — r4

Status: **EXPECTED FAIL / DO NOT GENERATE**. The final current validator is run against the preserved rejected first candidate. It returns `FAIL_DO_NOT_GENERATE` with exit status 1 because the candidate has the obsolete schema/status and lacks the required lineage registry, row allocations, role metadata, source hashes, and human review entries. This confirms refusal of a known-invalid artifact only. No accepted registry has passed, and the validator does not certify natural-language entailment.

The JSON records the validator hash and current hashes of the R75 plan, amendments, source crosswalk and audit spec. No corpus rows, model outputs, or evaluation inputs were created.

Reproduce (exit code 1 is expected):

```bash
python scripts/verify_faustus_r75_template_registry.py experiments/faustus_r75/template_manifest_candidate_v1.json
```
