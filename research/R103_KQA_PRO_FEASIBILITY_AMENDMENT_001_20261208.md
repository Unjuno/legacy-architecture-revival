# R103 KQA Pro Feasibility Amendment 001

**Registered:** 2026-12-08 UTC, before any fixture execution under the amended engine source.

## Trigger and scope

Post-registration source checks found two feasibility blockers that were not known when preregistration 001 was frozen. This amendment records them prospectively and narrows only the data-free source and synthetic-engine stage. It does not authorize KQA Pro payload access, model fitting, protected answer access, or an H1/H2/H3 claim.

## Source and rights gate

The first-party baseline README-linked archive URL returned an HTML Seafile page whose body said “Link does not exist”; the official project homepage returned HTTP 404. The first-party baseline issue #26 (opened February 2026, last updated November 21, 2026) points questioners to a Hugging Face copy supplied by a third party. That route is a mirror and is excluded by preregistration 001. No archive, row, label, or KB payload was downloaded or inspected. The R103 source/rights and split stage is therefore **NOT_RUN_SOURCE_UNAVAILABLE**, not a dataset-level feasibility failure. Do not retry the dead URLs unless an author-controlled official route is observed to change.

## Engine provenance gate

Preregistration 001 incorrectly described PyPI `kopl==0.0.5` as MIT. The PyPI JSON metadata for 0.0.5 has no license field and classifies the distribution as GPLv3; its wheel SHA-256 is `16f32e8f35b78b6c4aeaf9c217d72ff76e5adb97be380d806b3c088e94ef0f52`. Do not install or use that distribution until the provenance/terms discrepancy is independently resolved.

The author-controlled `THU-KEG/KoPL` repository's `main` resolved on this date to commit `486c07bd83ea32268ff90fa6942cc9f7e1574ae5`, dated 2022-03-31. At that commit, `LICENSE` is the MIT license (SHA-256 `4576e5fc6bafbdae22290430f5347127bb929c854b9c4f09a45dfa0a7d4c95f0`) and `src/kopl/kopl.py` exists (SHA-256 `95141bc689fd060233013da4fd603e45eb624c4d42ccc8ab6e20f3a621f546ce`). The GitHub tree, contents, and blob API report implementation blob `ae524402e65818f995708d9756591e92cff69ff9`, but locally computed Git blob SHA-1 from both raw and Contents API bytes is `f8f5d1eb0e90567bb51d7ea5ecde8c4caee93e02`. The bytes cross-check by SHA-256, but the repository's Git object identity is inconsistent across APIs. Therefore the official source has **not** been executed; this provenance integrity issue is unresolved. This source does not retroactively satisfy preregistration 001's pinned PyPI-engine condition or make the KQA Pro candidate executable. No engine package has been installed.

## Amended H/D/T/C/U for the data-free mechanics fixture

- **H:** Once official Git object identity is consistent and local dependency checks pass, the author's MIT-licensed KoPL source at pinned commit `486c07bd83ea32268ff90fa6942cc9f7e1574ae5` can execute a small independently authored synthetic suite covering each source-listed operation and branch/nesting/error behavior consistently with an independent literal reference.
- **T:** Resolve the Git blob identity discrepancy from a verified repository clone or an author-controlled corrected source archive, then inspect all imports/dependencies before implementing the fixture. Use a synthetic KB and hand-authored programs only. Preserve inputs, outputs, command, environment, source hashes, and per-case status. Do not fetch or import the PyPI package.
- **D:** PASS only if source integrity is exact, all registered cases execute, and independent/reference outputs agree with the official engine for all cases. Any unsupported operator, source-version mismatch, dependency conflict, or discrepancy is a FAIL/UNCERTAIN for this fixture only; do not claim KoPL dataset feasibility.
- **C:** The original baseline's `Program/executor_rule.py` could be behaviorally different; the two published parser routes may use different engines; synthetic coverage may omit KB/type corner cases; a matching fixture does not establish parity on KQA Pro records.
- **U:** Dataset access, archive terms/version, dataset split coverage, gold replay, and compute budget remain unknown. No historical-cause, H1, H2, or H3 claim follows.

## Status and preservation

R103 dataset feasibility is `NOT_RUN_SOURCE_UNAVAILABLE`; PyPI-engine provenance is `UNRESOLVED_LICENSE_CONFLICT`; the official Git-source synthetic fixture is `NOT_RUN_SOURCE_INTEGRITY_UNRESOLVED`. H1 and H2 remain `NOT_RUN`; H3 remains `NOT_TESTED`. The original preregistration is preserved unchanged, and this amendment supersedes only its mistaken PyPI-license statement and synthetic-fixture engine route. Do not use the Hugging Face mirror or any other non-authoritative copy.
