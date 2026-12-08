# R102 attempt 002 generator capacity fixture

Date: 2026-12-07. Status: **PASS — data-free generator mechanics only**.

The attempt-002 generator produced six in-memory fixtures, one for each registered fit/development and confirmation cell: `(256,2)`, `(256,8)`, `(800,2)`, `(800,8)`, `(800,32)`, and `(1600,8)`. Each request has exactly the serving keys `nodes`, `edges`, and `origins`; each includes 40 origins and eight planted witnesses for each of the five Table-2 properties. Every witness is a path in its graph and matches its registered Table-2 pattern. All witness-node capacity checks pass.

These use reserved mechanics-only seeds `770001,770003,770007,770009,770011,770013`; the verifier disallows them in attempt-002 data. No attempt-002 benchmark graphs, labels, fit, development scoring, or confirmation scoring were created.

Reproduce from the repository root:

```sh
python -m scripts.verify_r102_attempt002_generation_fixture --out results/r102_attempt002_generation_fixture_20261207_r1/generation_fixture_report.json
```

The raw report is `generation_fixture_report.json`; hashes are recorded in `SHA256SUMS`.
