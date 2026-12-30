# R80 typed-record mechanics attempt 003 (2026-12-08)

Decision: **PASS_MECHANICS_ONLY**. The strict prototype grammar and compiler match an independently authored symbolic ProbLog program on six project-authored cases under ProbLog 2.3.0. This does not test a QUITE record, model, natural-language mapping, generalization, inference efficiency, or H1/H2/H3.

## Scope and result

The hand-authored cases cover an unconditional annotated disjunction with explicit residual mass, a conditional AD with residual mass, positive and negated conditional literals, positive and negated evidence, and positive and negated queries. The parser also rejects six malformed records (noncanonical probability, negated head, extra field, AD duplicate outcome, invalid AD mass, duplicate evidence literal). Typed and independently named oracle posteriors match in every case:

| Case | Query/evidence summary | Typed | Independent oracle | Difference |
|---|---|---:|---:|---:|
| 1 | Unconditional road query | 0.656 | 0.656 | 0 |
| 2 | Evidence that weather is not cloudy | 0.820 | 0.820 | 0 |
| 3 | Evidence that weather is not sunny; query road is not safe | 0.8666666667 | 0.8666666667 | 0 |
| 4 | Given sunny, query conditional AD outcome `light=on` | 0.600 | 0.600 | 0 |
| 5 | Given not sunny, query `light=on` is absent | 1.000 | 1.000 | 0 |
| 6 | Unconditional probability of conditional outcome `light=on` | 0.420 | 0.420 | <1e-16 |

Attempt 001 stopped before record processing because its destination directory had been pre-created and the generator correctly refuses to overwrite an existing directory. Attempt 002 completed three simpler solver cases; it is retained unchanged as a partial precursor. Attempt 003 expands to the six cases above and is the current mechanics result.

## Reproduction

The isolated temporary install used Python 3.12.14 and ProbLog 2.3.0; it did not modify repository dependencies. From the repository root:

```sh
python -m pip install --no-deps --target /tmp/lav-problog-2.3.0 problog==2.3.0
PYTHONPATH=experiments/r80_typed_records python experiments/r80_typed_records/mechanics_fixture.py \
  --output results/r80_typed_record_mechanics_20261208_attempt004
PYTHONPATH=/tmp/lav-problog-2.3.0 python experiments/r80_typed_records/verify_mechanics.py \
  --fixture results/r80_typed_record_mechanics_20261208_attempt004/fixture.json \
  --output results/r80_typed_record_mechanics_20261208_attempt004/verification.json
```

Use a new attempt directory for each replay. The verifier does not import the grammar/parser; it uses fixed compiled-program and query fixtures plus a separately named, hand-authored oracle program. The archive records fixture/script hashes and the solver version. `SHA256SUMS` covers the committed attempt-003 artifacts and source files.

## H/T/D/C/U

* **H:** Can a strict typed surface representation preserve selected ProbLog rule/AD and query semantics for a small, explicitly bounded fragment?
* **T:** Parse and compile authored records, reject malformed cases, and compare posterior answers from a separate symbolic program with pinned ProbLog 2.3.0.
* **D:** All six fixture posteriors matched within 1e-12 and six invalid records were rejected: `PASS_MECHANICS_ONLY`.
* **C:** Compiler and oracle could share a conceptual misunderstanding; this fixture is small and was designed to match its own fragment. It contains no real QUITE conversion, no learned alias resolution, no repeated source-row composition, and no independent semantic annotator.
* **U:** Syntax/semantics for arbitrary QUITE clauses, multi-row mapping, negated categorical literals, evidence combinations, zero-probability queries, and exact source-to-alias canonicalization remain open. No runtime cost or capacity was measured.

## Boundary and next step

This validates only a typed serialization/compiler fragment, not that the fragment faithfully covers the QUITE target language. The fit-only audit shows conditional premises, multi-clause targets, negation, and evidence lists; next add a corpus-independent target-language inventory and hand-derived fixtures for each construct, then independently verify round-trip target/IR semantics before preregistration. Keep model/dataset interfaces out until that contract is complete. Fresh development and confirmation payload remain unopened; the R80 typed-record protocol is **DRAFT_NOT_REGISTERED**. Overall research objective remains **ACTIVE / NOT COMPLETE**.
