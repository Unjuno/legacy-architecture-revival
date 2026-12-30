# R75 trigger freeze-gate verification plan 004

Status: **PLAN FROZEN / NOT RUN**. Registered before the synthetic positive-path fixture. This is software-path verification only and cannot approve the R75 candidate.

## H / T / D / C / U

- **H:** If a temporary copy of r7 contains all structurally required frozen-source hashes, approved independent-human role declarations, per-form trigger-review linkage, and one accepted disposition for every computed same-label cross-split phrase overlap, the strengthened verifier can return `PASS_FREEZE_GATE`.
- **T:** Read the r7 registry JSON, build a temporary copy in a `TemporaryDirectory`, supply synthetic review metadata solely for fixture purposes, compute the exact overlap adjudication keys from the copied primary trigger phrases, then call the read-only `validate` function. Never write the synthetic registry into the repository or call a generator, model, or corpus tool.
- **D:** `PASS_SYNTHETIC_GATE_FIXTURE` if the temporary fixture returns `PASS_FREEZE_GATE` with no errors, review errors, or prior-cue hits. This is not a real review, candidate freeze, H1 result, or authorization. A failure is `FAIL_FIXTURE_PATH` and should be investigated without accessing data.
- **C:** The fixture validates one happy path with authored strings; it cannot establish that a genuine reviewer worksheet is correctly transcribed, that adjudications are truthful, that all negative cases work, or that downstream callers refuse generation correctly.
- **U:** One synthetic case based on r7 metadata, no real approval or task data, no broad branch coverage. Actual reviewer identity and positive candidate freeze remain NOT_RUN.
