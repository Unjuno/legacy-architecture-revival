# R107 generator component mechanics — 2026-12-08, r1

Status: **PASS_MECHANICS_ONLY; data-free; no graph generator invocation.** The generator implementation is drafted, but `generate_record` was not called. No graph record, label, fit/dev/confirmation row, model, or prediction was created.

## Reproduction

From repository root:

```bash
python scripts/check_r107_generator_mechanics.py
python -m py_compile experiments/faustus_r107/generator.py scripts/check_r107_generator_mechanics.py
```

The hand-authored checks confirm the exact 10-path-instance ordering from draft amendment 006, 15 total D* slots across those instances, beginning and ending values in the source-major noise-fact universe, Fisher–Yates `new_to_old` inversion, and a two-edge forward-I/inverse-F primitive-fact example. Invalid out-of-range fact indices and a malformed permutation are rejected. Both the runner and generator compile.

## H / T / D / C / U

- **H:** The pre-data witness schedule and primitive fact/node-mapping helpers have deterministic, testable mechanics.
- **T:** Run small manually specified path/index/permutation fixtures and compile the generator; never call the full record generator.
- **D:** `PASS_MECHANICS_ONLY`; 10 witness path instances, 15 D* slots, noise-universe endpoint map, permutation orientation and inverse traversal fixtures pass. Generated graph records and labels are both zero.
- **C:** These fixtures do not exercise end-to-end `generate_record`, its interaction with canonical serialization, density completion, or the independent path/Table-3 labeler. They do not certify an R107 dataset or clear source review.
- **U:** The independent exact-commit reviewer and complete resource budget are still outstanding. R107 remains `NOT_PREREGISTERED`; H3 `NOT_RUN`.

The exact helper and runner hashes are in `SHA256SUMS`. No registered generator call is permitted before the remaining gates.
