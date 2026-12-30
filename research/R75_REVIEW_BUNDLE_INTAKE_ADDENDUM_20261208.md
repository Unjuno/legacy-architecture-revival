# R75 three-sheet review intake addendum

Date: 2026-12-08

## Purpose and scope

This addendum records a structural intake check for the exact v8 r8 review packet. It covers the semantic worksheet, the trigger/tag worksheet, and the exact trigger-overlap worksheet as one hash-bound bundle. It does not change the candidate, fill any review answer, certify reviewer independence, establish semantic truth, or authorize data generation.

The verifier is [`verify_faustus_r75_review_bundle.py`](../scripts/verify_faustus_r75_review_bundle.py). It checks the candidate SHA-256, exact headers and row identities, form text/metadata bindings, required answer encodings, and the 66 expected overlap contexts. The `reviewed_primary_trigger_phrases` response must be a JSON array of strings. Trigger changes require a new candidate hash and renewed review. A structurally complete output still requires a maintainer's independent identity/conflict check and semantic audit; it never merges responses or changes freeze status.

## Hypothesis and minimum test

- **H:** the intake verifier accepts a complete, candidate-bound three-sheet bundle and rejects a wrong candidate hash or changed candidate text.
- **T:** run a synthetic complete fixture in a temporary directory, mutate the claimed hash, mutate one exact form, then audit the actual blank sheets.
- **D:** mechanics pass only if the synthetic complete bundle returns `STRUCTURALLY_COMPLETE_REQUIRES_INDEPENDENT_IDENTITY_AND_SEMANTIC_AUDIT`, both mutations return `NOT_READY_REVIEW_BUNDLE_INCOMPLETE_OR_MISALIGNED`, and the actual blank bundle also remains `NOT_READY`.
- **C:** the fixture may miss malformed encodings or reviewer-identity/semantic defects; existing independent validator coverage may not exercise this three-sheet binding.
- **U:** synthetic values are not a real review, and this test establishes code-path behavior only. No H1, H2, H3, accuracy, runtime, memory, or historical-cause claim follows.

## Reproduction and observed status

From repository root:

```bash
python -m py_compile scripts/verify_faustus_r75_review_bundle.py scripts/smoke_faustus_r75_review_bundle.py
python scripts/smoke_faustus_r75_review_bundle.py --output results/r75_review_bundle_verifier_smoke_20261208_r1/smoke_report.json
```

The synthetic smoke returned `MECHANICS_SMOKE_PASS`: 140 semantic rows, 140 metadata rows, and 66 overlap rows; the complete-shaped case took the expected structural-only status and both mutations were rejected. The real worksheets remain blank and hash-bound to candidate SHA-256 `d6725c732762b77d78f6947af44bc0aae6928c069b74d922d2ec2f9f8b3e0bdc`; their expected status is `NOT_READY_REVIEW_BUNDLE_INCOMPLETE_OR_MISALIGNED`. No data were generated and no model was loaded.

Software mechanics were checked on the repository's available Python environment; hardware timing, resource use, and energy were not measured because they are irrelevant to this structural audit. The exact smoke output and SHA-256 manifest are archived at [`results/r75_review_bundle_verifier_smoke_20261208_r1`](../results/r75_review_bundle_verifier_smoke_20261208_r1/README.md). Preserve the blank worksheets and any returned review separately. The next R75 action is intake of actual independent human review, not synthetic substitution.
