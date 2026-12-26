# R80 exact development replay availability check — attempt002

Status: **NOT_RUN_ENVIRONMENT_MISSING_INPUTS_AND_DEPENDENCY.** This check did not execute the R80 verifier or inspect/score any task rows. It records whether the current workspace can reproduce the previously archived six-seed replay.

## H / T / D / C / U

- **H:** The current workspace contains the exact inputs and dependency required to rerun the independent R80 development verifier against all six archived model/seed prediction sets.
- **T:** Check the committed tree for `results/r80_quite_h1_development_20261206_r1/{data_manifest.json,train.jsonl,development.jsonl}` and inspect availability of Python modules `numpy`, `problog`, and `transformers`; do not access a substitute or regenerate rows.
- **D:** **NOT_RUN.** `git ls-tree` contains no entries under `results/r80_quite_h1_development_20261206_r1/`; Python 3.12.14 can import NumPy but `problog` and `transformers` are unavailable. The verifier requires the exact development data/manifest and ProbLog to independently replay outputs. No verifier invocation occurred.
- **C:** The complete six-seed verifier replay is already preserved in the prior attempt001 archive and cross-audit. This environment check neither contradicts nor independently reproduces that result.
- **U:** No workspace-wide or external data search was performed. The verified absence is scoped to the current Git tree and runtime import path. No task payload rows, generated predictions, model weights, confirmation data, or official-test content were opened.

## Preserved prior result and re-entry

The previous [attempt001 archive](../hdc_revalidation_20261210_attempt001/README.md) records the independent ProbLog replay of 372 QEs over 1,122 prediction rows, with exact gold-oracle agreement and all six seeds at 0/60 numeric accuracy and 0/60 solver-valid. Confirmation remained unscored. Do not relabel this workspace availability check as a new replay.

To repeat attempt002's intended check, first make the exact authorized development data files and pinned ProbLog 2.3.0 environment available, verify all manifest hashes, then run `experiments/r80_quite_h1/verify_h1_gate_schema_v2.py` against the archived six-seed predictions. No model generation is needed or authorized by this recheck. No H1/H2/H3 or historical-cause status changes. Overall objective remains **ACTIVE / NOT COMPLETE**.
