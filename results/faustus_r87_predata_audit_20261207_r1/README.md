# R87 pre-data design and mechanics audit

Status: **PASS for finite mechanics and manifest/asset checks only; H1/H2/H3 NOT_RUN.** This archive contains no sampled benchmark rows, training labels, or model predictions.

- The provenance-preserving DFA matches a separately coded regex/type oracle on 15 typed-graph fixtures. Three additional diagnostics cover legacy V-path under-enumeration, corrupted-decision rejection, and same-origin exclusion. Inherited disjointness from a base type to a depth-two leaf, gold metadata poisoning, and missing evidence are explicitly exercised.
- The 72 project-authored controlled-language templates pass placeholder, uniqueness, direction, and split checks.
- The 16 scenario-family definitions pass a separate status audit. Base-class disjointness is inherited through descendant types; train/development/confirmation family lists remain balanced over the four outcome classes. This checks definitions only, not sampled data.
- The pinned BAAI/bge-small-en-v1.5 snapshot passes all manifest size/SHA256 checks. It was downloaded to `/tmp` and not loaded for inference.
- Installed CPU environment imports the pinned framework versions; `pip check` reports no broken requirements. `uv` resolves the hash-locked Python 3.12 set in a non-mutating dry-run with the embedded CPU wheel index. No model inference or benchmark generation was done.
- `source_hashes.json` binds the plan, mechanics, manifests, lockfile, and verifiers used for these checks.

Reproduce from the repository root:

```bash
python scripts/verify_r87_view_application_mechanics.py
python scripts/verify_r87_template_manifest.py
python scripts/verify_r87_scenario_manifest.py
uv pip install --dry-run --python "$(which python)" --require-hashes -r experiments/faustus_r87_view_application/requirements-lock.txt
python experiments/faustus_r87_view_application/download_model.py --model-dir /tmp/r87_bge_small_en_v1_5
```

Public checkpoint access used network; no paid API, paid compute, or restricted benchmark payload was used. Generator, independent rendered-row auditor, operational routes, and evaluation runner remain unimplemented. The H1 plan remains a draft; this archive does not authorize generating data or scoring H1.
