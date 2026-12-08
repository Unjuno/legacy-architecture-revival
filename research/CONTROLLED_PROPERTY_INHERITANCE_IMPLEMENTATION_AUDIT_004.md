# Controlled property-inheritance implementation audit 004

Date: 2026-12-08. Scope: completeness of the independent H2 answer-replay sampling frame.

## Finding

Audit 003 established route/cell-aware prediction identity, but another source-level gap remained: H2's deterministic five-KB sample was computed from the small worlds present in the replay input. A partial group was rejected by its expected 100/250 count, but an entirely absent seed/partition group could not be inferred from that input alone.

## Correction and evidence

Amendment 008B adds an explicit `--expected-h2-groups` argument. The verifier compares the caller's declared seed/partition inventory with the observed small-world groups and continues to enforce exact per-group counts, contiguous world indices, deterministic sampling, and prediction-row coverage. The mechanics suite now supplies an expected H2 group with an empty world input and requires a named rejection. Existing multi-route and overlapping-Q cells remain covered.

The run manifest must bind this group list, the exact complete partition input hash, and its independent dataset-audit report hash. The replay implementation alone cannot prove a caller supplied all intended files. No registered data were generated or scored.

## Limits and remaining gate

This is mechanics-only evidence. It does not establish model quality, H1/H2/H3, confidence intervals, end-to-end cost, or historical cause. The integrated runner and statistical gate adjudicator remain unimplemented and unreviewed; registered data stay gated.
