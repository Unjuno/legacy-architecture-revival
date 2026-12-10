# R75 trigger freeze-gate verification plan 002

Status: **PLAN FROZEN / NOT RUN**. Registered before the read-only verifier invocation. This is one negative-path behavioral verification, not a test of semantic labels or positive freeze readiness.

## H / T / D / C / U

- **H:** The strengthened registry verifier will fail closed on the existing unreviewed r7 candidate and report missing amendment bindings and trigger/reviewer records without touching task data.
- **T:** Run only `scripts/verify_faustus_r75_template_registry.py` against the existing `experiments/faustus_r75/template_registry_candidate_v8_r7.json`; preserve stdout, stderr, exit status, and exact input/source hashes. The script may read its explicitly configured prior template registries for cue checks. Do not call the corpus verifier, generator, H1 runner, model loaders, or any data access route.
- **D:** `PASS_NEGATIVE_GATE` if process exits nonzero, JSON status is `FAIL_DO_NOT_GENERATE`, and errors include the missing Amendment 007/008 source bindings, missing per-form trigger-review records, and missing overlap adjudications. Any exit 0, `PASS_FREEZE_GATE`, crash, or absent expected categories is `FAIL_VERIFICATION`.
- **C:** This verifies only rejection of the known unreviewed r7 candidate. It does not test a complete approved registry, every malformed-case branch, caller-level generation refusal, semantic accuracy, or reviewer independence.
- **U:** One negative input, no positive path or broad branch coverage. No task rows, labels, models, predictions, or evaluation data will be created. R75 remains NOT_READY_FOR_FREEZE regardless of the result.
