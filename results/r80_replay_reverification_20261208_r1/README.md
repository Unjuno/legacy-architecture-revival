# R80 saved-prediction replay re-verification r1

Date: 2026-12-08. This is a fresh replay of archived R80 development predictions through the committed ProbLog verifier; it does not retrain either T5 model and does not access confirmation/test data.

## Result

`INDEPENDENT_PROBLOG_REPLAY_MATCH`: all 1,122 saved prediction rows were replayed across 372 ProbLog query executions. Every gold-oracle outcome matched. The six model/seed runs each scored 0/60 numeric accuracy and 0/60 solver-valid numeric queries. The B pretrained route therefore fails its preregistered 95% solver-validity adequacy gate; `continue_to_confirmation=false`. Confirmation remains uncreated/unaccessed and H1 confirmation is `NOT_RUN`; H2/H3 are `NOT_TESTED`.

This independently confirms the previous R80 replay, rather than repeating neural generation. The zero-width bootstrap diagnostic is descriptive only: development contains one source network and cannot estimate network-level uncertainty.

## Reproduction

A Python 3.12.14 virtual environment used `experiments/r80_quite_h1/requirements-lock.txt`, including ProbLog 2.3.0. The verifier was run on copies of `summary.json` and `predictions_all_six.jsonl` under the expected temporary interface names, with source inputs from the immutable schema archive r2:

```bash
python experiments/r80_quite_h1/verify_h1_gate_schema_v2.py \
  --data-dir results/r80_quite_h1_schema_archive_20261206_r2 \
  --run-dir /tmp/r80-replay-reverification
```

The replay report, source/input hashes, and archive hashes are stored here. `verification.json` has status `INDEPENDENT_PROBLOG_REPLAY_MATCH`; full predictions and data remain in their original archives. No raw files were overwritten.
