# R63 design-only audit

Status: **PASS_DESIGN_MATRIX and PASS_CLOSURE_SAMPLER_FIXTURE; no data generated.**

- `factorial.json`: independently enumerates all 24 ordered assignments of four relation labels to body1/body2/head, checks all are balanced (six appearances per relation per role and six unused occurrences), and enumerates 96 schema × orientation × answer cells.
- `closure_fixture.json`: a separate one-rule join sees both derivations in the adversarial graph, identifies 28 UNKNOWN candidates, and excludes a deliberately wrong UNKNOWN label.

These checks cover a design matrix and tiny hand-authored fixture only. They do not establish all template meanings, generator adequacy, direction coverage of a generated dataset, independent second-reviewer approval, H1/H2/H3, or model quality. `closure_sampler_fixture.py` does not implement bulk data generation. R63-v3 remains blocked.

## Correction 003: tagged edge roles and orientation

The prior `schema_fixture_002.json` and amendment 002 are **invalid for orientation and observed-fact coverage**: they assigned direction counts from the loop flag and reported an incorrect per-cell relation count. Preserve those files, but do not interpret those fields. `tagged_schema_fixture_v003.json` is the replacement mechanics-only audit: each edge carries an explicit path/background role and assigned orientation. Across 48 schema×orientation cells it finds 48 degree-matched TRUE/UNKNOWN pairs, with 48 forward and 48 reverse tagged fact occurrences per relation. The theoretical schema-slot table remains separate from observed edge counts. See `correction_003.json` for script hash and complete result. No dataset was generated.
