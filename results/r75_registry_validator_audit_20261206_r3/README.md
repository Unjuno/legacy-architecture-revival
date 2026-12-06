# R75 registry validator fail-closed check — r3

Status: **EXPECTED FAIL / DO NOT GENERATE**. This run follows the validator update that binds preregistration/source-document hashes, verifies argument surface order and requires human adjudication for potential near-duplicates. It was run on the known rejected, obsolete candidate. It returns `FAIL_DO_NOT_GENERATE` with exit status 1 as intended. This is only a negative fail-closed check; no accepted registry has passed.

The JSON includes exact errors and code/source hashes. No corpus rows, model outputs, or evaluation inputs were generated.

Reproduce (exit code 1 is expected):

```bash
python scripts/verify_faustus_r75_template_registry.py experiments/faustus_r75/template_manifest_candidate_v1.json
```
