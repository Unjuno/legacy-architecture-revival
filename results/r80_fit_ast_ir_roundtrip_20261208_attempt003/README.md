# R80 fit-only typed AST IR and query adapter — attempt 003

Date: 2026-12-08. Status: **PASS_AST_AND_ADAPTED_POSTERIOR_PARITY (EXPLORATORY FIT-ONLY)**.

This run fixes attempt002's incorrect AST type check and attempt001's unclassified no-binding status. It preserves the exact fit target and IR roundtrip, then applies a benchmark-specific execution adapter: a source query `query(Goal, true)` is interpreted as a request to execute `query(Goal)`. That interpretation is supported by the official fit JSON QE schema and was checked against the original ASIA JSON answers for the two affected records. The source target itself remains unchanged in the archive.

## Results

- 583/583 fit target rows: original parse, IR equality, canonical render, and reparse all exact.
- 153/153 fit QEs: original and compiled paths have matching adapted statuses/probabilities; 131 numeric and 22 inconsistent-evidence; zero no-binding; zero mismatches; maximum absolute difference 0.0.
- The adapter changed two QE records: ASIA/asia0 record indices 2 and 3. Adapted original and compiled probabilities match the pinned official fit JSON answers: 0.05 and 0.01. The original JSON SHA-256 matches the source archive manifest (`1e14a1bf...457b1b63`). See `source_checks.json`.
- attempt001 remains preserved as emitted: its raw-query evaluation found two empty bindings. attempt002 remains preserved and explicitly invalid: an adapter bug produced a false PASS with zero adapter changes.

## Interpretation and limits

This is an exploratory fit-only compiler/execution conformance check. It establishes that the typed AST transport preserves the saved target and that this explicit benchmark adapter restores the two official numeric posteriors on ProbLog 2.3.0. It does not establish that the raw source targets themselves are directly executable under standard query semantics, nor does it train a natural-language-to-symbol mapping, evaluate held-out data, or compare any classical architecture to a neural baseline. It is not H1, H2, H3, historical-cause, or efficiency evidence. No development, confirmation, or official test data were accessed; no model was run.

## Reproduction

From repository root, with ProbLog 2.3.0 available (in this environment `PYTHONPATH=/tmp/lav-problog-2.3.0`):

```sh
PYTHONPATH=/tmp/lav-problog-2.3.0 python experiments/r80_typed_records/fit_ast_roundtrip.py --output results/r80_fit_ast_ir_roundtrip_20261208_attempt003
PYTHONPATH=/tmp/lav-problog-2.3.0 python experiments/r80_typed_records/verify_fit_ast_roundtrip_v2.py --run-dir results/r80_fit_ast_ir_roundtrip_20261208_attempt003 --output results/r80_fit_ast_ir_roundtrip_20261208_attempt003/verification.json
```

The separate source answer check fetches only the pinned official fit source `data/asia0.json` and verifies its recorded SHA-256 before comparing the two answers. Preserve every attempt; do not overwrite earlier reports.
