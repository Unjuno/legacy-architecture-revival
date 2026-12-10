# R90 data-free relation mechanics fixture

Date: 2026-12-07. Status: **PASS_MECHANICS_ONLY**. Ten hand-authored fixtures cover the frozen bounded relation rules. Marker execution and the separate relational-join oracle agree with every literal expected boolean (10/10); mismatches: 0. No language data, training examples, models, or splits were created.

## What was exercised

The schema contains directed `parent`, symmetric `sibling` and `spouse`, and derived `grandparent`, `aunt_uncle`, and `step_parent` queries. It tests valid two-edge paths, direction, symmetry, missing edges, wrong path order, duplicate facts, multiple middle nodes, a cycle, and the closed-world direct-parent exclusion for step-parent.

This confirms only the small symbolic core on ten fixtures. It does not test sentence parsing, semantic coverage, an adequate baseline, H1/H2/H3, latency or memory advantage, or any historical failure cause. The closed-world step-parent rule is a benchmark stipulation, not a claim about real-world kinship.

## Reproduction

```bash
PYTHONPATH=experiments python scripts/audit_r90_mechanics.py \
  --output /tmp/r90-mechanics.json
sha256sum -c results/r90_mechanics_fixture_20261207_r1/SHA256SUMS
```

The data-free specification, executor/oracle implementation, independent fixture runner, and raw JSON report are copied here. Next freeze the natural-language grammar, deterministic parser A, group keys, and MiniLM decoder interface. Do not generate fit/dev rows before those are committed. If a competent A is ceiling-level or the learned route fails its adequacy gate, reject/park the candidate without opening confirmation.
