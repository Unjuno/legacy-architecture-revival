# R107 prototype seed/ID namespace quarantine

Date: 2026-12-08. Status: **integrity correction; historical prototype artifacts preserved; no claim that any artifact is a valid registered experimental result.**

## Finding

Several R107 mechanics and cost-profile records reused the first draft's planned `107xxx` split seed and `split/seed/index` namespaces. Most were intended as shape-only or hand-authored examples, and the full generator was not invoked. However, the fit/dev/confirmation IDs overlapped the reserved IDs that a future registered R107 graph might have used. Exact content identity cannot be ruled out for the manually reconstructed record, and some later synthetic profiles explicitly reused the same IDs with different component streams. That is enough to compromise the intended provenance separation and to make prior claims of “no registered-namespace records” inaccurate.

Follow-up path-length and relation-direction diagnostics then inspected candidate `307xxx` seed streams. The later safe-ID resource profile used synthetic records under `900000+`; the label-mechanics smoke uses the isolated `fit/0/0` fixture identity. These are also prototype-only and must not be reused for eventual fit/dev/confirmation data. No namespace inspected or used so far is clean for the eventual study.

## Quarantined records and claims

Keep every raw report and source snapshot unchanged, but do not use the following as independent evidence about a future R107 dataset or as a final resource gate:

- `results/r107_duplicate_hash_profile_20261208_attempt001` through `attempt006`: shape records or collections reused `107xxx` graph identifiers; attempts 003–006 are not valid unique-provenance estimates for eventual registered inputs.
- `results/r107_independent_auditor_mechanics_20261208_r2`: its full hand-authored provenance fixture used `fit/107011/0`, a reserved planned identity.
- `results/r107_density_composition_mechanics_20261208_r1`, `r107_density_property_composition_mechanics_20261208_r1`, and `r107_density_relation_direction_mechanics_20261208_r1`: their path-stream summaries used `107xxx` candidate seeds and are historical prototype diagnostics only.
- Any derived measurements or explanations based on those records, including claims of no graph records in the planned ID namespace.
- `results/r107_duplicate_hash_profile_20261208_attempt007`: it avoids the earlier namespace overlap, so its timing remains a synthetic resource estimate, but its `900000+` IDs and `temporary_profile` streams are now reserved for this prototype only.
- `results/r107_independent_auditor_mechanics_20261208_r3` and `results/r107_label_distribution_mechanics_20261208_r1`: their fixture-only `fit/0/0` identity is isolated from production and must remain so.

Arithmetic-only counts that do not use a record or stream outcome remain useful as protocol arithmetic. The candidate-label lower-bound calculation is independent of seed values.

## Containment

- The `107xxx`, `307xxx`, and `900000+` ranges plus the exact `fit/0/0` fixture identity are prototype/quarantined. Do not reuse them for registered fit, dev, or confirmation data.
- No new production R107 seed namespace is assigned in this correction. Choose fresh disjoint ranges only after exact-commit independent review and protocol freeze; do not inspect seed-derived graph/path/label outputs from that final namespace beforehand.
- `generator.generate_record` now fails closed while `REGISTERED_GENERATION_ENABLED` is false. The auditor's prototype-ID validation requires an explicit opt-in; normal validation rejects records until a reviewed production namespace is set.
- Hand-authored mechanics fixtures now use the isolated `fit/0/0` identity and require an explicit fixture-only validation flag. They are not members of any planned seed range.
- The label-distribution reporter rejects confirmation by default and its fixture mode is limited to `fit/0/0`.

## Follow-up

Re-run any resource profile needed for planning with temporary IDs outside both quarantined ranges, then archive it as a prototype-only shape estimate. Independent review must include this incident and decide whether the design needs a new split/seed scheme. R107 remains `NOT_PREREGISTERED`, H3 `NOT_RUN`; the overall research goal remains **ACTIVE / NOT COMPLETE**.
