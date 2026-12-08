# R107 independent auditor mechanics — 2026-12-08, r1

Status: **PASS_MECHANICS_ONLY; data-free.** The separate auditor validates the canonical input schema and has its own per-pattern D*-closure evaluator and direct Table-3 candidate expansion. It imports neither `generator.py` nor `marker_states.py`. Its constants are a separate transcription of the same Norvig (1989) tables; this is algorithmic cross-checking, not independent semantic annotation.

## Reproduction

```bash
python scripts/check_r107_independent_auditor.py
python -m py_compile experiments/faustus_r107/auditor.py scripts/check_r107_independent_auditor.py
```

The hand-authored fixtures cover 27 regular-path cases (D* counts 0–2 at each position) and compare accepted halves with the separate regex-position oracle, compare canonical JSON bytes on one small record, check a manually calculated Ref+Ref→Reference Resolution candidate bit, and reject a duplicate primitive fact. Both code files compile. `audit_protocol_shape` is implemented but not exercised on a full 80-node protocol-shaped record, because no generated graph input is authorized yet.

## H / T / D / C / U

- **H:** A separately coded validator/path-closure/Table-3 route can reproduce small source-derived candidate outputs and catch malformed input without importing generator or DFA code.
- **T:** Run hand-authored paths, a canonical record fixture, a Ref+Ref class fixture, and one duplicate-fact negative probe.
- **D:** `PASS_MECHANICS_ONLY`; 27/27 path cases match, canonical bytes match, Ref+Ref returns the expected candidate bit, and duplicate fact rejection passes. Zero registered graphs and labels were created.
- **C:** The auditor and reference oracle implement the same Table-2/Table-3 transcription. A single positive collision fixture and duplicate rejection do not establish exhaustive data-audit correctness or semantic truth.
- **U:** The exact registered-shape validator, corpus-level split/isomorphism audit, full label replay, source review, and full resource budget remain untested/open. R107 is `NOT_PREREGISTERED`; H3 is `NOT_RUN`.

Source/report hashes are recorded in `SHA256SUMS`.
