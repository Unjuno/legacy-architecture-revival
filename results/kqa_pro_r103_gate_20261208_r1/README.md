# KQA Pro R103 source/engine gate, attempt 001

Date: 2026-12-08 UTC  
Status: `NOT_RUN_SOURCE_UNAVAILABLE`; `UNRESOLVED_LICENSE_CONFLICT`; fixture `NOT_RUN_SOURCE_INTEGRITY_UNRESOLVED`.

## H / T / D / C / U

- **H:** The preregistered first-party KQA Pro release and a provenance-verifiable, legally compatible KoPL engine can be used for the planned feasibility screen.
- **T:** Recheck only first-party discovery routes and package/repository metadata, without retrieving dataset payloads or installing a disputed package.
- **D:** Candidate passes source gates only if the linked author-controlled release is retrievable with an inspectable manifest/license and a version-pinned engine has consistent source identity and terms. Failure to retrieve is `NOT_RUN_SOURCE_UNAVAILABLE`, not a benchmark or architecture failure.
- **C:** The archive host may have transiently lost a link; repository APIs may report an incorrect blob ID despite identical bytes; a valid author-controlled route may exist outside the inspected pages.
- **U:** No archive version, payload, split coverage, executor parity, model quality, or compute estimate was observed. These data are insufficient to reject KQA Pro in general.

## Observations

- The first-party baseline README-linked Seafile URL returned HTTP 200 HTML rather than a ZIP; its page text says “Link does not exist”. The official project homepage returned 404.
- First-party issue #26 points to a third-party Hugging Face copy. The frozen protocol excludes mirrors; it was not accessed.
- PyPI JSON for `kopl==0.0.5` classifies the distribution as GPLv3; no package install was performed. This conflicts with preregistration 001's erroneous MIT description.
- Official KoPL GitHub `main` resolved to `486c07bd83ea32268ff90fa6942cc9f7e1574ae5`. LICENSE raw SHA-256: `4576e5fc6bafbdae22290430f5347127bb929c854b9c4f09a45dfa0a7d4c95f0`. `src/kopl/kopl.py` raw SHA-256: `95141bc689fd060233013da4fd603e45eb624c4d42ccc8ab6e20f3a621f546ce`; GitHub tree/contents/blob APIs report blob SHA `ae524402e65818f995708d9756591e92cff69ff9`, while the Git blob SHA-1 computed from identical raw/Contents bytes is `f8f5d1eb0e90567bb51d7ea5ecde8c4caee93e02`. No engine code was executed.

## Decision

No dataset bytes, question rows, labels, KB, or engine package were read/installed. No H1/H2/H3 experiment was run. Preserve the frozen R103 preregistration unchanged; see [Amendment 001](../../research/R103_KQA_PRO_FEASIBILITY_AMENDMENT_001_20261208.md). Resume only after author-controlled data distribution and engine provenance become verifiable.
