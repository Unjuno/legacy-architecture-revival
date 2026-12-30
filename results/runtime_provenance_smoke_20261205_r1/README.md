# Metadata-only runtime provenance smoke

**PASS, synthetic fixture only.** This check was added after the R40 worker benchmark accidentally imported spaCy while validating the installed model hash. The new helper uses `importlib.metadata` file records to hash an installed package tree without importing the target runtime package.

The smoke covers a temporary synthetic package tree and the pinned installed `en_core_web_sm` tree. The synthetic tree hash matches a direct byte/path digest. In a fresh child process, the installed tree digest matches the R40 freeze manifest (`c76f66236c59b15d4845365d5a2471d427317b9474dd1e8f68a9ef9165c54bab`), while `spacy` is absent from `sys.modules` both before and after the helper call. Validation/test data were not accessed; no benchmark or prediction was run. This is a harness regression check, not H1/H2/H3 or efficiency evidence.

Reproduce from repository root with the pinned R40 environment:

```bash
.venv-r40/bin/python scripts/smoke_runtime_provenance.py
(cd results/runtime_provenance_smoke_20261205_r1 && sha256sum -c SHA256SUMS)
```

Raw output: [`smoke.json`](smoke.json). Environment and source digests: [`metadata.json`](metadata.json). Code: [`runtime_provenance.py`](../../experiments/runtime_provenance.py) and [`smoke_runtime_provenance.py`](../../scripts/smoke_runtime_provenance.py). This utility is a validated building block only; a future benchmark still needs fresh isolated worker processes and an end-to-end integration audit before any efficiency claim.
