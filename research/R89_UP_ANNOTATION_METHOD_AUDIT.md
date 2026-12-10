# R89 Vietnamese UP annotation-method and repository-quality audit

Date: 2026-12-07. Decision: **HUMAN-ANNOTATION EVIDENCE FOUND; RELEASE-SPECIFIC METHOD AND LABEL QUALITY UNRESOLVED; EVALUATION BLOCKED.** This is an audit of primary publications and repository metadata/issues. No model was fitted and no corpus-level label profile or score was computed.

## Primary-source findings

Jindal et al., *Universal PropBank 2.0*, LREC 2022, pp. 1700–1711, DOI [10.18653/v1/2022.lrec-1.181](https://doi.org/10.18653/v1/2022.lrec-1.181), ACL Anthology [paper page/PDF](https://aclanthology.org/2022.lrec-1.181/). The paper's acknowledgements (printed p. 1707) thank Dao Do, Trang Tran, Hue Phan, and Cuong Le for manually annotating sentences from the Vietnamese Tatoeba corpus. This is direct evidence that human annotation of Vietnamese Tatoeba sentences was part of the project. The paper's Gold Data discussion (printed p. 1703) and Table 2 report English, French, Polish, and Portuguese gold statistics; they do not report a Vietnamese row count. The paper does not specify the annotation protocol, annotator agreement, adjudication, quality-control process, or whether the current 378-row file is exactly the annotated subset referenced in the acknowledgement.

The official GitHub repository's history places the Vietnamese `.conllup` file in the repository by 2022-05-12 and shows another upload on 2022-06-02, near the paper's publication period. This chronology supports, but does not prove row-for-row identity with the paper's acknowledged work. The current pinned file has 378 sentence records; the paper does not give that count for Vietnamese.

## Unresolved public quality reports

The official repository has two issues that were open with zero comments at retrieval (2026-12-07):

- Issue [#1, “Missing ARGS:SPAN”](https://github.com/UniversalPropositions/GOLD_Vietnamese-Tatoeba/issues/1) says span information exists in gold annotations but the exported CoNLL-U Plus file lacks the span column. The pinned release schema indeed declares `GOLD:PRED` and `GOLD:ARGHEADS`, not `GOLD:ARGSPANS`; span prediction must not be treated as an available target.
- Issue [#2, “Some errors in Gold_Vietnamese_Tatoeba data”](https://github.com/UniversalPropositions/GOLD_Vietnamese-Tatoeba/issues/2) reports eight types of possible defects: missing AM-NEG, punctuation annotation, dependency errors, SRL text, a missing column, incorrect translation, spelling, and missing roles. The issue contains 18 sentence-level examples. A post-access exact normalized-text containment audit found all 18 in the pinned 378-record file; 17 are among the 371 rights-verified candidate rows and one is among the seven unresolved rows. The 17 rights-verified examples occupy 17 singleton Tatoeba-link components. The 17 matching rows and components are quarantined from all later fitting, development, and evaluation. No sentence or role-label example is reproduced in the archive.

These are unresolved user reports, not an independent adjudication that the cited annotations are wrong. They are nevertheless a serious reliability risk. Excluding their examples does not validate the remaining data. With the separate seven-row rights exclusion and 17-row exposure quarantine, at most 354 rows remain as a candidate for a future protocol; this is not yet an authorized training/evaluation subset.

## Protocol deviation and containment

During public repository-history review, an API response included issue #2's token-level examples. This was unplanned access to labels before a split existed. [The deviation memo](R89_UP_ISSUE_EXPOSURE_CONTAINMENT.md) records the event and froze a hash-only containment procedure before running the overlap audit. The result archive retains only source metadata, issue category headings, hashes, component IDs, and counts. The raw issue body and source corpus were not saved in the repository. No model, split, or performance result exists.

## Decision and next step

R89 is **parked before modeling** until the project's missing annotation-method and quality evidence can be independently resolved. The official designation “Gold” and evidence of human annotation alone do not establish annotation reliability; unresolved issue reports make that distinction material. Do not use this candidate to claim H1, H2, H3, or historical failure causes. Continue with a fresh FAUSTUS-style or other rights-cleared task whose data quality, semantics, and independent split can be reviewed before labels are accessed. H1/H2/H3 remain `NOT_RUN`.

Reproducible containment output and code: [issue-example result](../results/r89_issue_example_containment_20261207_r1/README.md). Paper source fingerprint: PDF SHA-256 `533841fe0af7f0d50482e381b850c192940d7cfad095034e3b546be998b97917` (912,263 bytes); official source URL above.
