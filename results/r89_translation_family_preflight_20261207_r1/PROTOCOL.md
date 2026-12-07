# R89 amendment 004: official Tatoeba translation-link export

Date: 2026-12-07. **Preregistered label-blind source-family metadata audit.** This is a follow-up to the failed endpoint contract in [amendment 003](R89_UP_TRANSLATION_FAMILY_PREFLIGHT.md). It does not authorize role-label profiling, data splits, model fitting, or evaluation.

## H, T, D, C, U

**H:** The official Tatoeba `links.tar.bz2` export contains enough current translation edges to assign the 371 provenance-verified candidate rows to reproducible connected components for a later source-group split.

**T:** Use only the 371 `(text_sha256, Tatoeba ID)` mappings in [attempt 002](../results/up_gold_sentence_provenance_preflight_20261207_attempt002/README.md). The official index currently lists `links.tar.bz2` at 151,097,029 bytes with modification date 2026-12-05; the direct endpoint responds with `Last-Modified: Sat, 05 Dec 2026 06:15:17 GMT`. Source documentation says each row is a sentence ID and translation ID and the reciprocal link is present. Download that exact export URL only if both the live content length and Last-Modified header remain identical; otherwise stop and amend before processing. Compute and archive the downloaded byte SHA-256. Stream the tar archive and parse only two integer sentence IDs per tab-separated row. Build connected components across the complete link graph, then emit only the component key and size for each of the 371 eligible IDs. Do not extract sentence text, comments, contributors, audio, or labels; do not retain or commit the export or full edge list. Delete the downloaded compressed export after recording its hash and final aggregate. A standalone singleton is a valid graph component, not proof of no other source relation.

**D:** `PASS_METADATA_GROUPING_INPUT` only if the live source size matches the frozen catalog size, archive integrity and TSV schema pass, all rows parse as integer ID pairs, all 371 candidate IDs receive exactly one component assignment, and an independent replay reconstructs identical component assignments from the same export hash. Otherwise `FAIL_OR_UNCERTAIN`; do not split. Report component count and target-member size distribution. Passing shows only current link-export availability and deterministic grouping, not historical source completeness, non-leakage, annotation validity, adequate sample size, or H1/H2/H3 evidence.

**C:** The export is a current 2026-12-05 snapshot, not necessarily the link graph at the time of UP annotation; missing links and deleted sentences may occur; two related sentences may be connected by sources outside this file; graph components do not detect paraphrase/duplicate leakage; rows do not carry item-level historical license proof. The upstream file may change between the catalog check and download.

**U:** Official export catalog inspection found `links.csv` (460,750,846 bytes) and `links.tar.bz2` (151,097,029 bytes, `Last-Modified: Sat, 05 Dec 2026 06:15:17 GMT`). The official download page describes links as translation relationships and says reciprocal rows are present. No link export contents have been accessed. Amendment 003's API probe found no relation IDs in the sentence response; its other 370 lookups remain `NOT_RUN`.

## Stop boundary

This cycle can determine only whether official current translation-link metadata can support deterministic grouping. Regardless of outcome, audit the UP Gold annotation protocol and schema before any label use; then preregister rights-filtered splits and train-only baseline adequacy. If grouping is incomplete or adequacy cannot be demonstrated without opening a test set, park R89 and continue with a fresh FAUSTUS semantic task. H1, H2, and H3 remain `NOT_RUN`.
