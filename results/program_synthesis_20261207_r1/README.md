# Program synthesis and verifier reruns

Date: 2026-12-07. **R0 HDC exact-reproduction verifiers PASS; R80 saved-prediction replay PASS; no new model experiment.**

## H / T / D / C / U

- **H:** The committed R0 reproduction and R80 independent replay remain reproducible from their preserved artifacts in the current workspace.
- **T:** Re-run the R0 historical/reproduction consistency verifiers; independently rerun the R80 ProbLog saved-prediction verifier in its pinned temporary environment; compare the newly produced R80 JSON byte-for-byte with its prior archived report.
- **D:** R0 must match all 21 method/seed rows and 9,450 clean predictions. R80 must reproduce the saved metrics, 372 query executions, and a report byte-identical to the prior independent replay.
- **C:** Re-execution could fail due to environment drift or verifier nondeterminism; matching reports still do not prove that neural generation itself was independently reproduced.
- **U:** No training was repeated, no confirmation/test examples were accessed, and this verification does not establish architecture performance beyond the already registered studies.

## Outcome

All three R0 verifier commands passed. Historical and reproduced outputs agree for every saved clean prediction. The reproduced method/seed metrics also remain exact. Latency values are read from the saved run and are not a new benchmark.

R80's newly produced verification report has SHA-256 `f6b2db002b4a0699eafe03502a2caacda039bc2621a0537307b966e167b7637b`, identical to the previous archived replay report. It covers 1,122 prediction rows and 372 ProbLog query executions. All six generation runs remain represented in the saved output; each pretrained seed scored 0/60 numeric and solver-valid queries. The registered development gate fails and confirmation remains `NOT_RUN`.

## Reproduction

From the repository root, the R0 commands are:

```bash
python scripts/verify_hdc.py results/hdc_digits_pilot
python scripts/verify_hdc.py results/hdc_digits_reproduction_20261204/run_02
python scripts/verify_hdc_reproduction.py --historical results/hdc_digits_pilot --run results/hdc_digits_reproduction_20261204/run_02
```

For R80, use Python 3.12 and `experiments/r80_quite_h1/requirements-lock.txt`; copy the saved `summary.json` and `predictions_all_six.jsonl` to a temporary run directory as `summary.json` and `predictions.jsonl`, then run:

```bash
python experiments/r80_quite_h1/verify_h1_gate_schema_v2.py \
  --data-dir results/r80_quite_h1_schema_archive_20261206_r2 \
  --run-dir <temporary-run-directory>
```

The exact R80 report produced this cycle, metadata and R0 verifier stdout are preserved in this archive. `SHA256SUMS` binds the files. The original result archives were not modified.
