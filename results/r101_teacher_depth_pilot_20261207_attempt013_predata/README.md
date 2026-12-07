# R101 teacher depth-adequacy pilot 002 — pre-data attempt 013

Status: **DATA-FREE SCHEMA AND CPU-BUDGET PASS; REVIEW-GATE CHANGE UNDER VERIFICATION.** No registered task rows, labels, fits, predictions, or scores were created.

## H / T / D / C / U

- **H:** the Amendment 009 change can require a source-review attestation tied to the same frozen commit, while the unchanged pilot mechanics still pass their data-free checks and four-CPU-hour projection.
- **T:** inspect the changed generator/auditor path; run Python syntax compilation, `git diff --check`, and the existing in-memory schema/probe/collator/profile smoke. Do not invoke row generation.
- **D:** source and whitespace checks pass; all 192 probe cases and tensor-equivalence/gradient checks pass; projected CPU workload is at most 14,400 seconds; the code has a mandatory attestation argument bound to the frozen commit.
- **C:** the smoke ran against dirty working-tree source based on commit `e3d9967`; it does not validate a real external review attestation or authorize row generation. The attestation format is an auditable operator record, not cryptographic reviewer authentication.
- **U:** same-workspace mechanics, CPU-only host, and no registered data. The outstanding source review must cover the final committed revision, including Amendment 009 and the new gate. Existing review of the prior HEAD is not sufficient.

## Result

`PASS_DATA_FREE_SCHEMA_AND_BUDGET`. All three program seeds passed the ten-stratum schema audit and 64 probe pairs each (192 total). The optimized collator remained tensor-identical to the independent reference; head-embedding gradients were finite. The projected full-path CPU workload is 9,560.82 seconds against the 14,400-second cap. The model has 175,505 parameters. Environment and source hashes are in [mechanics_and_profile.json](mechanics_and_profile.json); that report explicitly records `working_tree_dirty: true` and source commit `e3d9967`.

The source now requires a JSON review attestation bound to the frozen commit, copies it into the input archive, records its SHA-256, and has the independent input auditor validate it. The updated source has not yet been committed, re-frozen, or independently reviewed. The registered data gate remains closed.

Reproduction of this data-free smoke:

```bash
PYTHONPATH=. python scripts/smoke_r101_teacher_pilot002.py \
  --report results/r101_teacher_depth_pilot_20261207_attempt013_predata/mechanics_and_profile.json
```
