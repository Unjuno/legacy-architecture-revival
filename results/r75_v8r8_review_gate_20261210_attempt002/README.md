# R75 v8 r8 review-gate verification — attempt002

**Status: `FAIL_DO_NOT_GENERATE`; expected human-review gate remains closed.** The validator was rerun after restoring the candidate-bound R75 plan byte-for-byte. Candidate SHA-256 is `d6725c732762b77d78f6947af44bc0aae6928c069b74d922d2ec2f9f8b3e0bdc`; the bound plan hash now matches. The validator confirms 140 normalized-unique forms, zero registered prior-cue overlaps and zero >=0.90 near-duplicate pairs, but returns exit code 1 because all 140 independent semantic decisions and trigger reviews are pending, all 66 exact cross-split trigger overlaps lack adjudication, and registry status is not frozen. No corpus data were generated.

Attempt001 preserves an earlier run that correctly caught a transient stale plan binding caused by an uncommitted local edit; it is not overwritten. This attempt is the current-source replay and supersedes attempt001 only for the present gate status.

Reproduce:

```bash
python scripts/verify_faustus_r75_template_registry.py experiments/faustus_r75/template_registry_candidate_v8_r8.json
```

The expected process exit is 1 while the review fields remain pending. Exact stdout, stderr, command, exit status and SHA-256 bindings are stored in `gate.json`, `stderr.txt` and `manifest.json`. This is a registry-readiness audit, not a human semantic ruling or H1/H2/H3 result.
