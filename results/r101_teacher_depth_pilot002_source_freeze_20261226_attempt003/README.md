# R101 pilot 002 exact-commit source freeze recheck — attempt 003

**Decision: `PASS_FREEZE_INTEGRITY_ONLY`; independent source review: `NOT_RUN`; registered input generation: still gated.**

On 2026-12-26, the freeze utility ran from a clean worktree at Git commit `8be33f96ca05b858eebfc8c37f72889f0f8c7e6d`. It emitted a manifest for all 28 paths declared by `scripts/freeze_r101_teacher_pilot002.py`. The archived `freeze_manifest.json` has SHA-256 `5e2ed07826f8bb606bd6199dddccfa4909d9001e0af1c9fa621151ee3d11d837`.

Reproduction from repository root:

```bash
PYTHONPATH=. python scripts/freeze_r101_teacher_pilot002.py --out /tmp/r101_teacher_pilot002_freeze_20261226.json
sha256sum /tmp/r101_teacher_pilot002_freeze_20261226.json
```

The freeze proves only that the registered inventory is present and hashable at the recorded commit. It is not an independent review, code approval, scientific result, or permission to generate task rows. The exact-commit reviewer attestation remains absent; status remains `NOT_RUN_SOURCE_REVIEW_PENDING`. No registered data, labels, fits, scores, or confirmation data were created or accessed in this attempt.

The execution environment was Linux, Python 3.12.14. The first invocation failed because sparse checkout omitted `experiments/r101_teacher_pilot002`; after expanding that tracked directory, the same freeze command completed. No source file was modified to perform the freeze. The temporary manifest was copied here verbatim.
