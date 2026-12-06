# R81 typed-IR mechanics fixture, r1

Status: **MECHANICS FIXTURE PASS; MODEL SCREEN NOT_RUN.** This is a four-query data-free fixture for the R81 compiler and fixed ProbLog executor. It is not benchmark evidence.

## Purpose

Check that a typed CPT representation compiles into the intended ProbLog clauses and that an independently written literal oracle reproduces hand-calculated posteriors. No QUITE payload, confirmation/test data, model, or external service was used.

## Result

The compiler emitted three annotated-disjunction CPT rules plus query/evidence clauses. A separate verifier, which does not import or call the compiler, replayed four literal programs through ProbLog 2.3.0. All four exact posterior values matched within `1e-12`:

| Case | Expected | Replayed | Absolute error |
|---|---:|---:|---:|
| `P(road=true | weather=true)` | 0.8 | 0.8 | 0 |
| `P(road=true | weather=false)` | 0.1 | 0.10000000000000002 | 1.39e-17 |
| `P(road=true)` | 0.59 | 0.59 | 0 |
| `P(weather=true)` | 0.7 | 0.7 | 0 |

Status is `INDEPENDENT_PROBLOG_ORACLE_MATCH`. The fixture compiler and independent verifier sources are [`mechanics_fixture.py`](../../experiments/r81_typed_ir/mechanics_fixture.py) and [`verify_mechanics.py`](../../experiments/r81_typed_ir/verify_mechanics.py). Raw fixture, manifest, and replay are retained in this directory.

## Reproduction

Using Python 3.12 and ProbLog 2.3.0:

```bash
python experiments/r81_typed_ir/mechanics_fixture.py \
  --output /tmp/r81_typed_ir_mechanics_replay
python experiments/r81_typed_ir/verify_mechanics.py \
  --fixture /tmp/r81_typed_ir_mechanics_replay/fixture.json \
  --output /tmp/r81_typed_ir_mechanics_replay/independent_verification.json
```

Hashes for generator, independent verifier, fixture, and replay are recorded in `manifest.json`; the independent verifier also records the fixture SHA and exact per-case solver values. The local runtime used Python 3.12 and ProbLog 2.3.0. This small deterministic fixture is not a statistical test and says nothing about learned representations, generalization, compute efficiency, H1, H2, H3, or historical failure causes.

## Next action

Implement and freeze the multi-network synthetic generator, split logic, text templates, model runner, full-path profiler, and separate scorer. Validate alias/template stratification and leakage controls before generating development data. The confirmation corpus remains ungenerated until the registered development gate passes.
