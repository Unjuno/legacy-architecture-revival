# FOLIO upstream metadata snapshot — attempt001

Date: 2026-12-10

Status: **`PASS_METADATA_CAPTURE_ONLY`; NO DATA PAYLOAD; NO EXPERIMENT.**

## H / T / D / C / U

- **H:** A pinned author-controlled FOLIO repository snapshot will distinguish the currently named public release and its split availability from the paper's general train/dev/test description.
- **T:** Query GitHub commit metadata for `Yale-LILY/FOLIO`, fetch only `README.md` and `LICENSE` from the returned latest commit, and compare with Han et al. (2024) and the existing R62 audit. No data file or row is requested.
- **D:** Metadata check passes if the exact commit/blob IDs are recorded and the README explicitly identifies public splits and any unreleased split; this does not pass data rights or benchmark readiness.
- **C:** GitHub's current default-branch view may change; repository-level license metadata may not establish rights for every artifact or a separately hosted release.
- **U:** No file content from the data directory, no sample/example, and no dataset hashes or labels were accessed. No independent reviewer or license authority was consulted.

## Captured metadata

| Object | Exact identity | Observation |
|---|---|---|
| Repository commit | [`5d7bb84c7edab3fb358e057d2807f19cf5cf5e2d`](https://github.com/Yale-LILY/FOLIO/commit/5d7bb84c7edab3fb358e057d2807f19cf5cf5e2d) | Verified head of `main` with `git ls-remote` |
| README | Blob `bf95b333f23036ad80ba1c8120d6254280fd8f46` | Names v0.0 train/validation files and calls the test set unreleased; points separately to a newer Hub release |
| LICENSE | Blob `33bec29d5181dfd57411f387bf7a0e60da1946d7` | CC BY-SA 4.0 license text |
| Primary paper | Han et al., [DOI 10.18653/v1/2024.emnlp-main.1229](https://doi.org/10.18653/v1/2024.emnlp-main.1229) | Describes story-level split methodology, but does not publish the test withheld by the current README |

The author README describes WikiLogic examples as newly written stories inspired by random Wikipedia topics, and HybLogic examples as natural-language stories written by annotators around logical templates. That contextualizes construction but is not an independent rights-chain verification for the distinct gated Hub release.

## Outcome and limits

`PASS_METADATA_CAPTURE_ONLY`. The finding supports keeping the author GitHub v0.0 release distinct from the newer Hub artifact. It does not clear the Hub license conflict documented in [R62](../../research/R62_FOLIO_PFOLIO_CANDIDATE_AUDIT.md), provide a public untouched confirmation set, or authorize any payload. No metric, model, or H1/H2/H3 result.

## Reproduction

Read the pinned README and LICENSE URLs above and compare their reported blob IDs to this archive. The source inspection was performed through GitHub metadata/file-content tools; no data paths were fetched. See the full interpretation in [R62 snapshot addendum](../../research/R62_FOLIO_UPSTREAM_SNAPSHOT_20261210.md).
