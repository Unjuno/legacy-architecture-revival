# R66 execution amendment 001 — pre-score JSON path fix

Date: 2026-12-06. This is a narrow implementation correction after the preregistered evaluator was launched once and before any model inference, prediction, metric, timing, or memory output.

## Observed deviation

Attempt 001 terminated while loading `oracle_rule_table.json`: `json.loads` received a `Path` object because `.read_text()` was placed outside its parentheses. The failure occurred at input initialization, before checkpoint loading or model inference. No prediction or metric file exists; the committed R66 data and audit are unchanged. The full error and status are in `results/r66_r65_transfer_scale_20261206_r1/attempt_001/`.

## Correction and frozen boundary

The evaluator now reads `(Path(data).parent / "oracle_rule_table.json").read_text()` and passes the resulting JSON string to `json.loads`. This does not change the model, extracted rules, input data, route, query set, timing order, bootstrap, memory collection, hypotheses, or any decision threshold. The fixed teacher checkpoint and extraction hashes remain those in the original R66 configuration. No output from attempt 001 is usable as a score.

- Original registered evaluator at commit `2b628c6`: SHA256 `29a282ec91dbc6f8fea25bbdfe72d9d719d4e6c4e651046062d2867b021b7f60`.
- Corrected evaluator: SHA256 `24cf0b5ef583d0559ca951069964b2d754a543c4a8dc9d4127b5062e17a1276a`.
- Audited data commit: `2543b2a`; unchanged.
- Corrected code and this amendment must be committed and pushed before any further scoring.

The overall research goal remains ACTIVE. This is an execution-code correction, not an experimental result or a reason to change the registered design.
