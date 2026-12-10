# R80 typed-record mechanics prototype

This directory contains a strict one-line parser/compiler prototype and a project-authored mechanics fixture. It does not yet implement QUITE conversion, variable-alias learning, corpus-specific schemas, a model, or a benchmark runner.

Run the generator with `PYTHONPATH=experiments/r80_typed_records python experiments/r80_typed_records/mechanics_fixture.py --output <new-attempt-directory>`. The solver verifier is independent of `record.py`; run it with ProbLog 2.3.0 on the generated `fixture.json` using `PYTHONPATH` to the isolated package path. The exact successful command, output and SHA-256 values are in [attempt003](../../results/r80_typed_record_mechanics_20261208_attempt003/README.md).

The prototype uses the fragment `rule`, `ad`, and `qe`, generic `state(variable,value)` atoms, signed categorical literals, and explicit AD residual mass. The six authored fixture cases pass against a separately named oracle. This mechanics check does not establish the target language is fully covered; inspect the research protocol draft before extending the format.
