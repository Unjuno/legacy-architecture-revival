# R75 trigger freeze-gate synthetic negative branch sweep — attempt 001

**SYNTHETIC METADATA ONLY — NOT A HUMAN REVIEW, NOT A REAL CANDIDATE APPROVAL.**

Status: **PASS_NEGATIVE_BRANCH_SWEEP / ACTUAL FREEZE READINESS NOT RUN** (2026-12-07).

Plan 007 was committed before execution. The new `scripts/smoke_r75_trigger_gate_synthetic.py` created temporary copies of r7 with fabricated role/date/rationale metadata and 66 synthetic overlap adjudications. The unmodified synthetic baseline reached `PASS_FREEZE_GATE` with zero errors and zero prior-cue hits. Nine one-field mutations each returned `FAIL_DO_NOT_GENERATE` with the targeted diagnostic:

- reviewed trigger phrase mismatch
- invalid ISO review date
- missing overlap adjudication
- duplicate overlap adjudication
- unexpected overlap adjudication
- `REVISE_CANDIDATE` overlap decision
- malformed split pair (including an unhashable member)
- non-independent trigger reviewer role
- non-independent semantic reviewer role

The run completed with `PASS_NEGATIVE_BRANCH_SWEEP`. Python syntax compilation and `git diff --check` passed. Every synthetic candidate lived in an automatically deleted `TemporaryDirectory`; no registry or workbook in the repository was modified. No rows, labels, fits, predictions, corpus, model assets, or evaluation data were accessed or generated.

This checks nine verifier branches and one software-positive path. It does not validate the truth of any reviewer information, actual reviewer independence, an authorized registry, downstream callers, or every possible malformed JSON document. The actual r7 remains unfrozen. Full concise outcomes: [`branch_sweep.json`](branch_sweep.json). Reproduction source and plan hashes are in [`SOURCE_SHA256SUMS`](SOURCE_SHA256SUMS).
