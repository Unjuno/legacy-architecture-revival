# R80 official fit-answer audit — attempt 001

Date: 2026-12-08. Status: **FAIL_FIT_GOLD_ANSWERS; EXPLORATORY SOURCE INTEGRITY AUDIT**.

The fit-only ProbLog execution route (ProbLog 2.3.0, with the query annotation adapter from R80 AST attempt003) was compared against `answer` fields in the official QUITE JSON files at pinned commit `2d5197b867452da937ab9cd44091ec962da8a0b4`. Each fit JSON SHA-256 was required to match the existing R80 data archive manifest before its labels were used. The fit JSON provides 153 answers: 147 numeric and 6 negative undefined-posterior sentinels.

## Results

- 133/153 match the official answer under this exploratory numeric tolerance of absolute error ≤1e-6: 127 numeric, 6 inconsistent-evidence sentinels.
- 20/153 differ: 16 official numeric answers are rejected as inconsistent evidence in CHILD/child2; four numeric results differ beyond 1e-6 (ALARM/alarm0 QE 2; INSURANCE/insurance1 QE 2; INSURANCE/insurance2 QEs 15 and 22).
- The four finite numeric deltas are recorded in `verification.json`; no alternative tolerance was registered before the audit. They remain numerical discrepancies rather than formal threshold decisions.
- CHILD/child2 has 44 premise target rows and 17 QE rows. All 44 premise targets use the entity constant `child`; all 17 QE targets use `person`. The original natural-language QEs vary in wording, but share this target constant mismatch.
- A separate post-hoc counterfactual probe in `probes/child2_entity_alignment.json` replaces `(person,` with `(child,` only in CHILD/child2 QE source. All 16 positive/numeric JSON answers then match within 1e-6; the remaining negative sentinel remains inconsistent evidence. Because this substitution was chosen after observing the mismatch, this is diagnostic evidence for a likely entity-alignment defect, not confirmatory proof of the data-generation cause.

## Interpretation

This audit changes the reading of attempt003: its PASS establishes AST transport and original-versus-compiled execution parity under the adapter, but not parity with every official fit answer. In particular, identical execution paths can share the same source/label mismatch. The 16 CHILD cases are plausibly explained by `person` versus `child`; the cause of the four remaining numeric deltas is unresolved. The previously known ALARM source/text discrepancy is relevant context but is not yet shown to explain QE 2's delta.

This is fit-only source integrity work. It did not train or evaluate a model, access held-out data, establish historical failure causes, or test H1/H2/H3 or efficiency. Treat the tolerance as exploratory and preregister a numeric agreement policy before any confirmatory follow-up.

## Reproduction

```sh
PYTHONPATH=/tmp/lav-problog-2.3.0 python experiments/r80_typed_records/audit_fit_json_answers.py --run-dir results/r80_fit_ast_ir_roundtrip_20261208_attempt003 --output results/r80_fit_gold_answer_audit_20261208_attempt001/verification.json
PYTHONPATH=/tmp/lav-problog-2.3.0 python experiments/r80_typed_records/probe_child2_entity_alignment.py --output results/r80_fit_gold_answer_audit_20261208_attempt001/probes/child2_entity_alignment.json
```

Both commands read fit groups only. The first fetches and hash-checks official fit JSONs. The second is explicitly post hoc and must not be treated as a preregistered correction or held-out test.
