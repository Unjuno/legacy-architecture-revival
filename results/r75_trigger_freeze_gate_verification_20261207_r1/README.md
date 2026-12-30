# R75 trigger freeze-gate verification — attempt 001

Status: **PASS_NEGATIVE_GATE / POSITIVE FREEZE PATH NOT TESTED / NO DATA GENERATED** (2026-12-07).

## H / T / D / C / U

- **H:** The strengthened verifier will reject the existing unreviewed r7 candidate and report the new missing trigger/reviewer constraints.
- **T:** Ran `PYTHONPATH=. python scripts/verify_faustus_r75_template_registry.py experiments/faustus_r75/template_registry_candidate_v8_r7.json`, read-only. The verifier reads the candidate registry and the previously registered template/cue sources used by its prior-cue audit. No corpus verifier, generator, H1 runner, model loader, or data route was called.
- **D:** **PASS_NEGATIVE_GATE.** Exit code 1; JSON status `FAIL_DO_NOT_GENERATE`; stderr empty. It reports both Amendment 007 and 008 source-hash mismatches, missing `trigger_review` records for all 140 forms, missing overlap-adjudication list, and 66 computed same-label cross-split exact phrase intersections. The r7 draft is correctly rejected. Full output: [`verifier_report.json`](verifier_report.json).
- **C:** This is one known-negative input. It does not verify a valid positive registry, all malformed field cases, caller-level generation refusal, semantic correctness, or actual reviewer independence.
- **U:** One negative candidate only; positive freeze path and complete branch coverage remain `NOT_RUN`. No rows, labels, models, predictions, or evaluation data were created.

## Exact artifacts

- Candidate input SHA-256: `3e9e1ddca1e0c41dbea473c2459bd5e96409d539ebe9f81420d7e041ca78dd50`.
- Verifier SHA-256: `c13c50e88ca4da5a0370bd35ea15b82b7627618541108c4d4c1859fe493ac962`.
- The plan was committed before execution in commit `1d76ac3`; full command and report are archived. `SHA256SUMS` covers all attempt files.
