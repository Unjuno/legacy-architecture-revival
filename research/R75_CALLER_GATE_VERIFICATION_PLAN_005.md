# R75 caller-level freeze-gate verification plan 005

Status: **PLAN FROZEN / NOT RUN**. Registered before invoking the generator or runner. This is a fail-closed guard check with the known-unreviewed r7 candidate, not a data-generation attempt.

## H / T / D / C / U

- **H:** The R75 development generator and H1 runner will reject r7 before loading data/model inputs or creating output artifacts.
- **T:** Invoke only the development mode of `scripts/generate_faustus_r75_data.py` and the development stage of `scripts/run_faustus_r75_h1.py`, both with the existing r7 registry and unique nonexistent `/tmp` output paths. Supply nonexistent placeholders for runner input/model paths. Capture stdout/stderr/exit codes and inspect that neither output path was created. Static source order has been reviewed: registry validation precedes row generation, corpus reads, model load, and archive writes.
- **D:** `PASS_CALLER_REFUSAL` if both commands exit nonzero with a registry-gate refusal and both output paths remain nonexistent. Any output creation or progress past the registry gate is `FAIL_SAFETY`. Do not retry by editing the registry or bypassing flags.
- **C:** This tests only negative refusal for r7. It does not test the positive caller flow, every CLI mode, confirmation gate handling, or prove that all file-system side effects are absent in all failure cases.
- **U:** One failed-freeze registry, one environment. No rows, labels, models, predictions, or evaluation data are authorized or generated.
