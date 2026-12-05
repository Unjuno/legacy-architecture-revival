# R63 design-only audit

Status: **PASS_DESIGN_MATRIX and PASS_CLOSURE_SAMPLER_FIXTURE; no data generated.**

- `factorial.json`: independently enumerates all 24 ordered assignments of four relation labels to body1/body2/head, checks all are balanced (six appearances per relation per role and six unused occurrences), and enumerates 96 schema × orientation × answer cells.
- `closure_fixture.json`: a separate one-rule join sees both derivations in the adversarial graph, identifies 28 UNKNOWN candidates, and excludes a deliberately wrong UNKNOWN label.

These checks cover a design matrix and tiny hand-authored fixture only. They do not establish all template meanings, generator adequacy, direction coverage of a generated dataset, independent second-reviewer approval, H1/H2/H3, or model quality. `closure_sampler_fixture.py` does not implement bulk data generation. R63-v3 remains blocked.
