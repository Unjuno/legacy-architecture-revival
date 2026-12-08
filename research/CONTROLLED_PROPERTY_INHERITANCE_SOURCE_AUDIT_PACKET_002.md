# Controlled property-inheritance source audit packet 002

Status: **prepared for independent review; not reviewed; no authorization to generate registered data.** This packet supersedes packet 001 as the current review guide. It covers the source path inventory in `scripts/verify_controlled_property_run_manifest.py::CODE_ROLE_PATHS`, with hashes in [packet 002 source SHA256SUMS](CONTROLLED_PROPERTY_INHERITANCE_SOURCE_AUDIT_PACKET_002_SOURCE_SHA256SUMS). Review the exact current full commit shown by `git rev-parse HEAD` after this packet is committed. A later source change requires a fresh review target.

The required reviewer report is an external local input, not a file committed into the clean source target. The runner validates `status`, exact commit, complete reviewed-path inventory and source hashes, development recommendation, and confirmation-gate retention. It does **not** authenticate reviewer identity or prove independence. The review process must separately establish reviewer identity, role, conflicts, and that the reviewer is not the author of the inspected implementation. A same-author or synthetic PASS report is not evidence; do not generate any registered train/development data unless an actual independent review is complete and verified.

## Code inventory

The packet binds all 16 current roles: study specification, generator, dataset auditor, runtime, confirmation policy, integrated runner, H1/H2/H3/oracle route runners, statistics adjudicator, prediction/extraction/timing replayers, statistics core, and gate finalizer. The SHA file is machine-readable as `sha256  repository/path  # role` and was generated directly from `CODE_ROLE_PATHS`.

## Review scope

Read the preregistration and Amendments 001–028, plus implementation audits 001–025. Pay particular attention to:

- Exact data-access order: source report, pinned model manifest and local model bytes, and confirmation authorization must validate before opening task-world inputs. No implicit model download or confirmation access is allowed.
- Train-only fitting and expected seed/partition/scale/world inventory; no split leakage; confirmation must bind the development manifest, exact fit input, model heads and fit configuration.
- Route semantics and complete-path boundaries for A/B, C/D, E/G, and diagnostic O; route F remains excluded. H1/H2/H3 evidence remains independent.
- Exact extraction/prediction/timing completeness, row identities, invalid output handling, graph oracle replay and replay-bound statistics.
- Query-weighted per-seed accuracy, paired world/KB bootstrap, fixed RNG schedule and the correct speed ratio estimands/cells.
- Lane-specific confirmation eligibility and complete interval coverage. Global source/data integrity failures must block all lanes; one lane's quality failure must not silently stand in for another lane's outcome.
- The Amendment 027 streaming aggregation: combined JSONL must remain byte-equivalent, child files preserved, row counts complete, incomplete terminal lines rejected, and parent/child RSS described without mislabeling the conservative sum as a simultaneous peak.
- The Amendment 028 output ownership rule: every preexisting path is rejected without mutation; `failure.json` is written only into a directory successfully created by the current invocation; previous failure files are never overwritten.
- Failure preservation: an incomplete run cannot become a PASS manifest. Profile-only warm-ups must not enter registered scored files.
- The frozen 21,600 process-CPU-second / 12-GiB budget and 1.5× margin still cover data generation, fitting, route execution, replay, statistics and model loading. The recent streaming fixture is mechanics-only and cannot substitute for a full temporary profile.

## Required report fields

The report must include:

- `status`: `PASS` only after every critical issue is resolved; otherwise `BLOCK`.
- Full `commit` and every path in `CODE_ROLE_PATHS` exactly once in `reviewed_paths`.
- `code_sha256` matching the source manifest exactly.
- Findings with severity, evidence, disposition, and any required correction.
- Reviewer identity, review role, conflict-of-interest declaration, and a statement that the reviewer did not author the reviewed implementation.
- `data_generation_recommendation`: `ALLOW_DEVELOPMENT` only if appropriate, otherwise `BLOCK`.
- `confirmation_gate_retained: true`.

The report should not claim that a source review establishes task quality, efficiency, H1/H2/H3, historical failure causes, or permission to run confirmation. After a valid report exists, the maintainer must verify reviewer identity and independence, bind the exact external report into the run, and perform the full temporary resource gate before any registered development generation.

## Current gate

No independent report has been requested or received. The runner remains `IMPLEMENTED_NOT_RUN`; no registered worlds, model routes, or task outcomes are present. H1/H2/H3 remain `NOT_RUN`. The overall research goal remains ACTIVE / NOT COMPLETE.
