# NatLog provider interface attempt002 — audit expectation failure

**Status: `FAIL_AUDIT_EXPECTATION`; no corpus, labels, WordNet queries or model fit.** The corrected report contains all six case outputs. All three provider arms match on valid UP, DOWN, reverse-direction and static-fallback fixtures; the conflicting static senses and bidirectional positives both abstain. The unsupported insertion is correctly rejected before any lexical provider call.

The report's overall status is FAIL because the verifier incorrectly required two directional-provider calls even for the unsupported insertion case. That expectation contradicts the preregistered fail-closed behavior: unsupported alignment must reject before querying any provider. The observed zero B/C provider calls are correct. The first reporting exception in attempt001 is preserved separately. The implementation rule is clarified and the verifier corrected before attempt003; the actual engine remains unchanged.

Raw report and exact source snapshot are included. This is mechanics only and says nothing about benchmark scope, quality, H1/H2/H3, or efficiency.
