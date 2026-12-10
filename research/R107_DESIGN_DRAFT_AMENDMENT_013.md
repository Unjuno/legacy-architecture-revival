# R107 design draft amendment 013: quarantine prototype seed namespaces

Status: **integrity correction; no official fit/dev/confirmation corpus exists.** Prototype records and stream diagnostics used seed/ID values that the draft had reserved for future splits. This amendment supersedes every prior statement that those artifacts were isolated from the planned identity namespace.

## H / T / D / C / U

- **H:** Prototype shape, duplicate, or path-stream artifacts may overlap a future R107 graph when they reuse its planned `split/cluster_root_seed/graph_index` identity or deterministic stream key.
- **T:** Inventory active R107 code and archives; trace graph UIDs, split seed ranges, and path/noise stream derivation; preserve affected reports and add quarantine notices without rewriting raw outputs.
- **D:** The full `generate_record` routine was not invoked and there is no official registered split corpus. However, Attempts 001–006 constructed temporary shapes/collections with IDs in the planned `107xxx` namespace; attempt 002 of the independent auditor also used a hand-authored `fit/107011/0` record+manifest. Later density-composition checks exposed candidate `307xxx` witness-length streams. It is not possible to certify those artifacts as independent of future records with the same identities/keys. Their final evidence status is `QUARANTINED_POTENTIAL_NAMESPACE_OVERLAP`.
- **C:** The temporary noise sampler used component strings different from the generator in some profiles, and the manually authored record may differ from the eventual record. That does not restore provenance independence because identities overlapped and exact identity was not checked before use.
- **U:** No byte-for-byte comparison against a production-generated record was performed; none is needed to quarantine. This incident does not establish that a registered corpus was created, nor that content is identical. It identifies a preventable seed/ID leakage risk.

## Containment and current status

1. Preserve all historical archives unchanged; see the [quarantine inventory](R107_RESERVED_SEED_REUSE_QUARANTINE_20261208.md) and per-result notices.
2. Do not reuse the `107xxx`, `307xxx`, or `900000+` namespaces, or the exact `fit/0/0` fixture identity, for R107 fit/dev/confirmation. The 107 namespace was reused by prototype records; 307 was inspected for path composition; 900000+ was used for a synthetic resource profile; and fit/0/0 is fixture-only.
3. No replacement production seed schedule is assigned now. Assign fresh ranges only after exact-commit independent review and protocol freeze. Do not inspect seed-derived records, path lengths, labels, or output statistics from that clean final schedule before the registered analysis.
4. `generator.generate_record` is now fail-closed (`REGISTERED_GENERATION_ENABLED = False`). The normal auditor rejects prototype IDs unless its explicit prototype flag is supplied. The isolated `fit/0/0` hand-fixture path requires a separate fixture-only flag and cannot enter production fit/dev reporting by default.
5. The density-allocation and candidate-label mechanics scripts continue only as explicitly labeled prototype diagnostics. No H1/H2/H3 outcome or resource pass is claimed from quarantined artifacts.

The official registered split corpus remains uncreated; R107 remains **NOT_PREREGISTERED**, H3 **NOT_RUN**, and the overall research objective **ACTIVE / NOT COMPLETE**. Continue source, protocol, and implementation review while preserving the independent-review gate.
