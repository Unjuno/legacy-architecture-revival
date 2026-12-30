# R62 FOLIO upstream snapshot 001 (2026-12-10)

Status: **SOURCE-METADATA UPDATE; NO DATA FILES ACCESSED; CANDIDATE STILL CONDITIONAL.** This additive note pins the current author-controlled GitHub metadata after the earlier R62 audit. It does not change the FOLIO/P-FOLIO data gate or authorize payload use.

## H / T / D / C / U

- **H:** The current first-party FOLIO repository may clarify which release is presently public, whether a held-out evaluation split is available, and what license is declared for that repository snapshot.
- **T:** Read the default-branch README and LICENSE at the latest GitHub commit returned on 2026-12-10; compare the release note with the primary EMNLP 2024 paper and the prior R62 rights/split audit. Do not fetch train, validation, or test data files.
- **D:** Keep FOLIO conditional unless an exact release/version has an authoritative rights path and a genuinely untouched story-grouped confirmation set. Do not infer authorization for a differently hosted or transformed release from a repository badge.
- **C:** GitHub README and repository-level license metadata may not establish rights for every third-party component or a later Hugging Face release. A private/unreleased test or separate data terms may exist but are not established here.
- **U:** No dataset bytes, records, examples, or labels were accessed. This metadata snapshot does not verify row counts, split contents, current data hashes, license authority for the Hugging Face release, or contamination.

## Findings

1. `git ls-remote` verified the `main` branch head as [`5d7bb84c7edab3fb358e057d2807f19cf5cf5e2d`](https://github.com/Yale-LILY/FOLIO/commit/5d7bb84c7edab3fb358e057d2807f19cf5cf5e2d). At that commit, `README.md` is blob `bf95b333f23036ad80ba1c8120d6254280fd8f46` and `LICENSE` is blob `33bec29d5181dfd57411f387bf7a0e60da1946d7`.
2. The pinned README calls the repository's available files `folio-v0.0` train and validation and says the test set is unreleased. It also points to a newer Hugging Face release described as having quality improvements and error fixes. Therefore the repository page does not provide an untouched public test member for this cycle, and the newer release must not be conflated with v0.0.
3. The pinned repository declares Creative Commons Attribution-ShareAlike 4.0 in its LICENSE. The README describes WikiLogic as newly written stories inspired by randomly selected Wikipedia topics and HybLogic as human-authored natural-language realizations of syllogism templates. These statements improve provenance context but do not independently establish the grant for a distinct Hugging Face version or every transformation/annotation.
4. The primary paper remains Han et al., *FOLIO: Natural Language Reasoning with First-Order Logic*, EMNLP 2024, [DOI 10.18653/v1/2024.emnlp-main.1229](https://doi.org/10.18653/v1/2024.emnlp-main.1229), also [arXiv:2209.00840](https://arxiv.org/abs/2209.00840). It describes story-grouped train/validation/test splits; this paper-level description does not make the current repository's unreleased test available.
5. The rights mismatch recorded in [R62](R62_FOLIO_PFOLIO_CANDIDATE_AUDIT.md) remains: the author GitHub release declares CC BY-SA 4.0, while the pinned Hub metadata in that audit declares MIT and is gated. The correction repository's CC BY 4.0 notice applies to its curated artifact as described by that repository; it does not by itself reconcile the original GitHub and Hub releases.

## Decision

Keep original FOLIO/P-FOLIO at **`CONDITIONAL_CANDIDATE; NO PAYLOAD`**. This check confirms that the author GitHub snapshot has story IDs and an explicit share-alike license, but only v0.0 train/validation are identified as available there and the Hub release/terms differ. It supplies no fresh confirmation split and no experiment. The existing R62 plan remains: resolve the exact release and rights lineage before any payload action; otherwise prioritize a separate, explicitly licensed task with a frozen story/source-group split. Overall objective remains **ACTIVE / NOT COMPLETE**.

## Sources

- Yale-LILY/FOLIO, pinned [README](https://github.com/Yale-LILY/FOLIO/blob/5d7bb84c7edab3fb358e057d2807f19cf5cf5e2d/README.md) and [LICENSE](https://github.com/Yale-LILY/FOLIO/blob/5d7bb84c7edab3fb358e057d2807f19cf5cf5e2d/LICENSE), checked 2026-12-10.
- Han et al., [EMNLP 2024 paper](https://doi.org/10.18653/v1/2024.emnlp-main.1229), DOI 10.18653/v1/2024.emnlp-main.1229.
- Prior project audit: [R62 FOLIO/P-FOLIO candidate audit](R62_FOLIO_PFOLIO_CANDIDATE_AUDIT.md).
