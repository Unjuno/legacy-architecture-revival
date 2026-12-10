# R80 fit-only typed AST IR roundtrip — attempt 001

Date: 2026-12-08. Status: **AST_ROUNDTRIP_PASS; POSTERIOR_PARITY_UNCERTAIN**.

This exploratory, fit-only conformance check converts each existing R80 fit target into a typed generic AST JSON representation, emits ProbLog source from that IR, reparses it, and compares the original and compiled programs under ProbLog 2.3.0. It accessed only the existing fit partition; it did not train a model, query development/confirmation/test, or measure efficiency. It is not an H1/H2/H3 result.

## Outcomes

- 583/583 fit target AST rows roundtrip exactly through the saved IR and rendered source.
- All 153 fit QEs have identical evaluator status on original and compiled source; 129 yield one numeric result, 22 raise inconsistent evidence, and 2 return zero result bindings. Among numeric cases, max absolute probability difference is 0.0.
- The two zero-binding cases are ASIA/asia0 QEs at record indices 2 and 3. A direct replay confirms both original and compiled evaluator outputs are `{}`. The independent verifier has no explicit `no_query_binding` category and maps both sides to `query_count_error`; its aggregate terminal gate then treats anything other than numeric or inconsistent evidence as failure, even though statuses match. Thus `FAIL_PARITY` is a verifier gate/category limitation, not an observed original-vs-IR mismatch. The result remains archived as emitted; no outcome was rewritten.

The counts do not establish that all 153 cases have semantically correct answers: fit JSON omits answer labels, and no independent semantic oracle was used. The 22 inconsistent-evidence cases and two no-binding queries require a separately defined applicability/semantics analysis before any stronger claim.

## Reproduction

From repository root, with ProbLog 2.3.0 on `PYTHONPATH` (in this environment: `/tmp/lav-problog-2.3.0`):

```sh
python experiments/r80_typed_records/fit_ast_roundtrip.py --output results/r80_fit_ast_ir_roundtrip_20261208_attempt001
PYTHONPATH=/tmp/lav-problog-2.3.0 python experiments/r80_typed_records/verify_fit_ast_roundtrip.py --run-dir results/r80_fit_ast_ir_roundtrip_20261208_attempt001 --output results/r80_fit_ast_ir_roundtrip_20261208_attempt001/verification.json
```

The first command creates the IR and manifest. The second currently exits 1 because its terminal category gate rejects the two zero-binding queries, despite zero parity mismatches. This behavior is part of the preserved record and should be repaired in a subsequent attempt with an explicit preregistered status policy, not by editing this report.

## Limitations and next step

This is only syntax-preserving AST transport for the existing formal targets. It does not encode natural-language input, learn features or knowledge, exercise a legacy reasoning mechanism, validate target correctness, compare to a lightweight neural model, or evaluate speed/memory. Next: define and freeze the correct query applicability/status taxonomy against the benchmark format; independently establish the intended result for no-binding and inconsistent-evidence QEs; update the verifier and rerun into a new attempt directory, preserving attempt 001. Continue only to a development experiment once the protocol and fit/source integrity gates are met.
