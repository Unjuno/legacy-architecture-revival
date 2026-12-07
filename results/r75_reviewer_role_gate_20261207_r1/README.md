# R75 reviewer-role gate correction — attempt 001

Status: **STATIC IMPLEMENTATION COMPLETE / BEHAVIORAL TEST NOT RUN / NO DATA GENERATED** (2026-12-07).

A source audit found that the registry verifier accepted any approved review role containing `human`, although the candidate review packet requires an independent reviewer. The preregistered [plan](../../research/R75_REVIEWER_ROLE_GATE_PLAN_001.md) and [Amendment 008](../../research/R75_PREREGISTRATION_AMENDMENT_008.md) now require the approved semantic review role string to identify both an independent and a human reviewer. The verifier binds Amendment 008 in `source_hashes`.

Python syntax compilation and `git diff --check` passed. No behavioral test was run. This check only validates a self-reported role string; it does not prove identity or independence. The review packet's reviewer identity, affiliation, date, conflict statement, and externality still require human verification. Existing r7 remains invalid under Amendment 007/008 and no data generation is authorized.

This is gate hardening, not an independent review, semantic decision, H1/H2/H3 result, or historical-cause finding. Hashes of the implementation and amendment are in [`SOURCE_SHA256SUMS`](SOURCE_SHA256SUMS).
