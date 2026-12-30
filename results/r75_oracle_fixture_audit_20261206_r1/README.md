# R75 independent path oracle fixture audit

Status: **PASS for registered hand-authored mechanics fixtures only**. This result is not a benchmark or model score. No R75 text templates were generated or scored.

## Scope

A new declarative relational oracle implements Norvig's Table 2 `I-D*-S-C-D*` Elaboration and `F^- -S^- -I-D*` Filler halves using joins and reflexive/transitive closure. It is compared against the repository's existing nine-state marker propagation plus Table 3 collision proposer. The query parser is checked on the fixed R75 grammar.

The fixtures cover a positive collision with two D steps, a D cycle and duplicate F edge; missing F; wrong C type; Filler and Elaboration ending at different targets; and exclusion of a shared marker ID. All oracle target sets exactly match the marker engine. Code, fixture, source-crosswalk and runtime hashes are embedded in `oracle_fixture_audit.json`.

## Reproduction

From repository root:

```bash
python scripts/verify_faustus_r75_oracle_fixtures.py > results/r75_oracle_fixture_audit_20261206_r1/oracle_fixture_audit.json
```

Environment observed: Python 3.12.14, Linux x86_64. This is a design mechanics audit; it does not validate natural-language templates, train models, create dataset rows, or authorize validation/confirmation generation.
