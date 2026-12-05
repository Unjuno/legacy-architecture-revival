# R63 train feasibility attempt 002

Status: **FAIL_PREFLIGHT; no models fit.** This is a separate generator implementation/seed attempt; the prior failure remains unchanged. Data SHA-256: `c5691869fbdb635f9823eb87e859bc5d9e6d580de6d43af71f162be7f5ca3f72`; manifest SHA-256: `75a88b4a41e7b672515121eb3ff3ef650b47e811f7b44317ad488e310f70289c`.

The independent row replay matched all 12,000 rows and labels were balanced 6,000/6,000. But `derived_from` appears only as the inferred rule head, never as an observed fact. Other relation source/target directions are unbalanced at 16,000/4,000. These patterns confound relation type, position in the inference schema, and direction, making extraction quality uninterpretable. No model was trained; no dev/confirmation split was generated or accessed. Preserve as a failed train-only preflight.

## Additional role-conditioned audit correction

A post-archive cross-tab of relation × rule role found role confounding: `derived_from` never occurs in a body position across the three fixed schemas; `contains` is the only head in one schema, and other relations have fixed role frequencies. The previous brief note overstated direction imbalance. The initial verifier's `direction_counts` derived orientation from opaque entity-ID suffixes, which are not a valid semantic direction measure; orientation balance is therefore **NOT_MEASURED** in this attempt. This correction is additive; it does not rewrite the raw JSONL or initial audit. R63-v2 remains **FAIL_PREFLIGHT** because relation and rule role are confounded.

## Initial audit metric limitation

The initial `independent_audit.json` `direction_counts` field is not accepted as an orientation measurement: its comparator is based on opaque entity suffixes. Preserve the JSON as generated, but exclude that field from scientific interpretation. The independently verifiable role-by-relation cross-tab in `role_direction_correction.json` is the basis for the failure decision.

## Independent semantic-label audit

A separate execution over each row's observed gold facts and frozen two-premise rule found **43 label errors**: 43/6,000 `UNKNOWN` queries are actually derivable because distractor edges can join into the rule body; 0 `TRUE` mismatches were observed. The first row replay only established serialization parity and did not validate all alternate rule firings. This independent semantic audit is archived as `semantic_integrity_audit.json`. R63-v2 therefore fails label integrity as well as relation/rule-role coverage; no model was fit.
