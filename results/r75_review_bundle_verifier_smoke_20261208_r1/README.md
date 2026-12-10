# R75 three-sheet review intake mechanics check

Date: 2026-12-08

Status: **PASS_MECHANICS_ONLY; actual review bundle NOT_READY.** This is a software structural check, not an H1/H2/H3 experiment or an approval of the candidate.

The synthetic test used temporary placeholder answers and checked three cases: complete-shaped worksheets, wrong candidate hash, and altered candidate form text. It returned the expected structural-only completion status for the first and rejected both mutations. The actual v8 r8 sheets remain blank. Applying the same verifier to them returned `NOT_READY_REVIEW_BUNDLE_INCOMPLETE_OR_MISALIGNED`, with 140 semantic rows, 140 trigger/tag rows, and 66 overlap rows present, but 2,504 missing/invalid-answer structural errors (700 semantic, 1,540 metadata, 264 overlap). The checksums are bound to candidate `d6725c732762b77d78f6947af44bc0aae6928c069b74d922d2ec2f9f8b3e0bdc`.

The test does not establish semantic correctness, naturalness, reviewer identity/independence, conflicts, model quality, runtime, memory, energy, or historical cause. It generated no data, loaded no model, and did not modify actual review worksheets or the candidate. Full hypothesis, decision rule, command, and limits are in [the intake addendum](../../research/R75_REVIEW_BUNDLE_INTAKE_ADDENDUM_20261208.md).

Reproduce from repository root:

```bash
python -m py_compile scripts/verify_faustus_r75_review_bundle.py scripts/smoke_faustus_r75_review_bundle.py
python scripts/smoke_faustus_r75_review_bundle.py --output results/r75_review_bundle_verifier_smoke_20261208_r1/smoke_report.json
```

The blank bundle summary is `blank_bundle_audit.json`; the synthetic mechanics output is `smoke_report.json`. `SHA256SUMS` preserves their digests.
