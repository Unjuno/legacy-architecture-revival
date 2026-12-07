# R101 teacher depth-adequacy pilot 002 — Amendment 011

Registered before task rows, labels, fitting, or scoring. This amendment corrects the independent RNG replay scope and makes downstream source checks compatible with append-only research commits. It changes no hypothesis, task, model, metric, seed, or decision threshold.

## Sequential PCG64 stream replay

Amendments 003/005 define one PCG64 generator per program×split and consume it continuously across graph draws. The prior auditor reconstructed every graph from a fresh stream, which did not independently verify the actual generator sequence after graph 1. The input auditor now initializes one replay stream per split and advances it across graph rows in order. The data-free smoke generates three consecutive graphs for each registered fit seed and requires exact graph and sidecar equality from a separate stream. Label audits likewise reconstruct the single per-split label-selection stream across all graph rows, including negative selection, query shuffling, opaque IDs, target order, and strata order. A separate parity script now calls the production `label_graph` function and compares its complete output with the independently implemented reconstruction for three sequential in-memory fixtures per registered program seed; it no longer duplicates the labeler as its test subject.

## Frozen source identity across later commits

The exact clean reviewed HEAD is required when generating input rows and when labeling after the input audit, as registered. After that gate, audits, training, scoring, replay, and append-only result commits may run on later repository HEADs. Those stages bind to the immutable freeze manifest, review attestation, their hashes, and all frozen source-file hashes instead of incorrectly requiring HEAD to remain unchanged. The independent label auditor itself verifies every frozen source-file hash, and training reports the frozen source commit rather than whichever archival HEAD happens to be current. This preserves source identity while allowing transparent archival and replay. The input-stage auditor still requires the exact frozen commit before accepting generated rows.

This amendment is a prospective audit correction, not a result about model adequacy, H1/H2/H3, historical failure causes, or architecture efficiency. It authorizes no data generation; the exact final source still needs independent review and a matching attestation.
