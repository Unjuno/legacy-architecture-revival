# R75 v8 r8 review-gate verification — attempt001

**Status: `FAIL_VERIFICATION_STALE_BINDING`; NO DATA GENERATED.** The command was run while this workspace temporarily contained an uncommitted dated paragraph in the plan bound by the candidate. The registry validator correctly detected that the current plan hash did not match candidate r8's pinned hash. Candidate r8 itself was not changed, and the registry remained fail-closed. The workspace-only paragraph was removed before the next attempt.

This failed verification is preserved as an execution-order error, not evidence against the candidate. It returned 208 errors, including the expected pending-review items and one stale plan-hash error. No corpus/model/benchmark data were read or generated. The corrected current-source replay is [attempt002](../r75_v8r8_review_gate_20261210_attempt002/README.md).

The captured output and command manifest are retained for audit. `gate.json` records the exact candidate and validator hashes observed during this attempt.
