# R67 multi-program neural-to-rule transfer

**Status: PREREGISTERED; implementation source prepared; registered data NOT_RUN.** The study asks whether R65's frozen query-marked R-GCN-to-16-rule-table compilation pipeline works across three independently sampled one-step rule programs. The protocol is [R67 preregistration](../../research/R67_MULTI_PROGRAM_H2_PREREGISTRATION.md). No R67 train/dev/confirmation corpus or outcome has been generated.

## Implementation preflight

- R67-specific generator and independent closure/split auditor are present; the small smoke corpus passed with zero errors and zero train/dev entity overlap.
- The frozen query-marked R-GCN copy, program-specific trainer, probe compiler, isolated per-seed runtime table writer, development/confirmation evaluator, retention bootstrap, independent outcome replay, RSS profiler/audit, dev gate and final adjudicator are implemented.
- `verify_r67_fixtures.py` checks model tensor shape/finite gradients, all 16 rule pairs, and a two-edge runtime answer. Latest corrected fixture: `implementation_fixture_retry_003.json` PASS.
- A temporary two-cluster train/dev pipeline trained three one-epoch smoke teachers and generated 16 rules plus runtime table files for each. This was a mechanics smoke only; its fit/accuracy values are not research evidence, no confirmation was generated, and temporary data/checkpoints were deleted.
- Two fixture setup failures are preserved immutably under `attempt_001/` and `attempt_002/`; corrections were committed before retries. They do not reflect failed R67 research hypotheses.

The preregistered code/config/source hash manifest is `PREREG_SOURCE_SHA256SUMS.txt`. Commit the source manifest first, then rerun the temporary fixtures. Registered R67 data generation remains blocked until the complete source set is pushed and the post-commit smoke passes. Preserve any failure and amend before retry.

## Planned run structure

Each program seed gets its own config, train/dev data, teacher checkpoints, compiled rules and independent report. Only programs with `PASS_DEV_GATE` receive confirmation data. The runtime loads only the compact per-seed rule table; oracle tables are auditor-only. Confirmatory outcomes require fresh 4,800-cluster corpora, independent closure/entity audit, full prediction replay, paired bootstrap, isolated teacher/student RSS measurements, and frozen per-program/family adjudication.
