# R69 source amendment 003

The source check immediately after amendment 002 found a syntax error in the edited independent replay script: a newline had been omitted between timing-summary validation and bootstrap recomputation. This was caught by `py_compile` before bootstrap or replay ran and before any confirmation data were generated. The failure is preserved at `results/r69_query_density_20261206_r1/development_evaluation/attempt_004/attempt.json`.

Amendment 003 separates those statements into explicit replay steps. It changes no scoring, bootstrap, or adjudication logic. Run compilation and all development replays before confirmation generation.
