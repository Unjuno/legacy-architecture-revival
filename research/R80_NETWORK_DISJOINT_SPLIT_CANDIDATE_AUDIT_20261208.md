# R80 next-cycle network-disjoint split candidate audit

Date: 2026-12-08. Status: **SOURCE-METADATA ONLY; ADVANCE TO A FULL PREREGISTRATION DRAFT. No candidate payload accessed.** This is a split-design audit, not an experiment or data-access authorization.

## Why a new split is needed

The frozen R80 development split contained only HAILFINDER. All A/B-by-seed routes failed the frozen adequacy gate, so confirmation correctly remained unopened. Later audits found 114/375 B premise outputs and 12/186 B QE outputs at the full 256-token generation allowance; token IDs were not retained, so EOS at the boundary is unknown. The HAILFINDER vocabulary audit also found all 759 premise predicate-symbol occurrences unseen in fit. These are two distinct observable risks (generation-format validity and predicate mapping); neither establishes the training cause. HAILFINDER development is closed to tuning and must not be reopened.

## Metadata and rights basis

Use only the pinned official QUITE `Metadata.csv` audit at repository commit `2d5197b867452da937ab9cd44091ec962da8a0b4`, Git blob `0d568d0e7d92151994e374c2ffc55a6e6d3de55d`, SHA-256 `19f9c3d23620f803f59d425f89f86c7a6875e84a8d1cf2a19831739b7f6d9818`. It records 30 subnetworks over 14 source networks: 16 train, 4 validation, 10 test. The official metadata has source-network overlap between published partitions, so those partition labels alone do not provide a clean network holdout.

The current official README and author-maintained Hugging Face card state that corpus text is CC BY 4.0; the repository references but omits `LICENSE_CORPUS`. Use attribution, do not use the separately AGPL-3.0 reader, and preserve the missing-license-file caveat. The candidate assignment below is for a full preregistration draft only; before any payload access, that draft must state the allowed files and confirm the corpus terms/provenance remain acceptable under the project policy.

## Proposed source-group assignment

| Project role | Source network | Official partition to use | Metadata status | Payload status |
|---|---|---|---|---|
| Fit | ALARM, ASIA, CHILD, INSURANCE, MUNIN | Official train | Existing R80 fit groups; used only as training data | Previously accessed as fit; reuse only for fit |
| New development | DIABETES, HEPAR2 | Official train | DIABETES is train-only; HEPAR2 also has an official-test subnetwork | R56 marked both train groups reserved/unopened; verify current artifact and access ledger before any read |
| New confirmation | CANCER, PHYTOPHTHORA, WIN95PTS | Official test only | CANCER and WIN95PTS are test-only; PHYTOPHTHORA also has official validation data | No payload access recorded; do not access until new protocol and development gate are frozen |
| Exclude | HEPAR2 official test; PHYTOPHTHORA official validation; all other overlapping or previously used groups | Any | Prevent same-source cross-role reuse | Do not fetch |

This assignment is source-network-disjoint between project roles: five fit groups, two development groups and three confirmation groups have no source-network names in common. HEPAR2's official-test subnetwork and PHYTOPHTHORA's official-validation subnetwork are excluded because their source networks have already been assigned to another role within this proposed custom design. The source list comes from the metadata-only R50 audit; no target counts or example text were inspected for DIABETES, HEPAR2, CANCER, PHYTOPHTHORA or WIN95PTS.

The confirmation set would be a public held-out set, not a sealed test. It has only three source networks, so network-cluster intervals will be low-resolution; `UNCERTAIN` must remain available. Do not describe it as the official paper's original source-disjoint test, because the release metadata contradicts that claim.

## Prospective experiment and gates

This split supports a candidate H1 study only if the full protocol is frozen first. The substantive target should be **text → canonical typed probabilistic records → deterministic compiler → fixed ProbLog**, with canonical symbols derived from the observed text/context rather than copied from unseen private target IDs. Compare it with direct text-to-ProbLog generation using the same model family, plus a closed-grammar/lexicon symbolic baseline and a gold-structure oracle. The key mechanism comparison is typed-record versus direct-source output; both must use the same training examples, model initialization, optimizer and fixed ProbLog version. The oracle is diagnostic only. H2 attention-free transfer and H3 executor superiority remain separate future hypotheses.

Before any payload is read, the full preregistration must freeze: source assignments and exact file allowlists; treatment of undefined posteriors; typed record grammar and canonicalization; answer/evidence alignment; leakage controls; A/B/C/O details; seeds; train-only output-budget rule; per-seed development adequacy thresholds; clustered uncertainty; full-path and offline costs; rights and artifact policy; and resource caps. Run data-free hand-authored mechanics and resource probes first.

If subsequently authorized by that freeze, access only DIABETES and HEPAR2 official-train rows for the development screen. Do not request confirmation payloads unless O is exact and every learned route clears the predeclared solver-validity and answer-accuracy gates. If the development candidate fails or lacks enough answerable questions, stop it as `FAIL_ADEQUACY` or `NOT_RUN_INSUFFICIENT_DATA`; do not substitute another network after seeing results.

## H / T / D / C / U

- **H (prospective H1):** On fresh source-network-held-out QUITE groups, learned text-to-canonical-typed-record parsing improves complete ProbLog answer accuracy and program validity over direct text-to-ProbLog generation, with the same probabilistic executor.
- **T (this audit):** Reconcile group identities from the pinned metadata and prior access ledger; assign fit/development/confirmation source groups; record rights caveats and unaccessed payloads. No model run or payload access.
- **D (this audit):** Advance only if every project role is source-network-disjoint, held-out groups are recorded as unaccessed, and a candidate license basis is documented. These metadata conditions pass provisionally; legal/operational use and payload adequacy remain conditional.
- **C:** Metadata can be stale or differ from the paper; tiny network counts may dominate uncertainty; paraphrase and hidden pretraining may explain transfer; typed serialization may not resolve semantic ambiguity; the fixed executor may not be the bottleneck.
- **U:** Exact DIABETES/HEPAR2 and confirmation counts, label quality, source-text/BN asset provenance at the file level, canonicalization feasibility, resource cost, and any H1/H2/H3 outcome are unknown. No historical-cause claim follows.

## Decision

`ADVANCE_TO_FULL_PREREGISTRATION_DRAFT; NOT_REGISTERED; NO_PAYLOAD_ACCESS`. Next: write and freeze the task-level typed-record specification and data-access protocol; independently check the no-leak source assignment and compute budget using metadata and authored fixtures. Only after those artifacts are committed may the development groups be requested. Overall objective ACTIVE / NOT COMPLETE.
