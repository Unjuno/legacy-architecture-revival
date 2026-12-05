# R63 train feasibility attempt 001

Status: **FAIL_PREFLIGHT; no models fit.** This immutable generated screen was a pilot, not a preregistered confirmation. Data SHA-256: `beab761d2aa45e2ed1cd9b361a35f18e9593f3dc1f39cc46cc54b5f208257ab0`; manifest SHA-256: `75a88b4a41e7b672515121eb3ff3ef650b47e811f7b44317ad488e310f70289c`.

The independent structural replay matched all 12,000 rows and found 6,000 TRUE / 6,000 UNKNOWN. However, direction coverage was completely one-sided for every relation (see `independent_audit.json`). Relation occurrence was also confounded with fixed rules. This violates the frozen requirement that both directions occur per relation. Do not train a model, tune on these data, or infer H1/H2/H3. Preserve as a failed generator attempt.

## Orientation metric correction

The initial verifier's `orientation_counts` compared source/target ID strings. All generated IDs share the same lexical layout, so those counts are not a semantic direction-balance measurement. Preserve the original JSON as generated, but exclude this field from scientific interpretation; orientation is **NOT_MEASURED**. The 12,000-row independent structural replay remains valid only for serialized generator parity. The attempt remains a generator preflight failure/invalid for model training because the train-only coverage protocol was not met.
