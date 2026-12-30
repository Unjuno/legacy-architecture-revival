# R99 official Prolog variant scope — attempt 001

Date: 2026-12-07. Status: **PASS_SOURCE_STATED_TERMS_FOR_NAMED_OFFICIAL_PROLOG_FILES; WASP XML NOT_CLEARED.** This is documentation-only candidate screening. No dataset file, sentence, logical form, or example payload was accessed.

## H / T / D / C / U

- **H:** A usable official GeoQuery source branch can be limited to UT Austin's named Prolog-format files, avoiding reliance on the separately hosted WASP XML for which the reviewed materials do not explicitly state dataset license scope.
- **T:** Read only the UT Austin GeoQuery data page, WASP User's Manual, and Geoquery Functional Query Language documentation. Fingerprint each page. Cross-check the page's named files and stated lineage against the intended branch.
- **D:** PASS the source-stated terms gate only for the files explicitly named on UT Austin's page: `geobase`, `geoqueries880`, `geoqueries250`, and `geoquery`, each in Prolog format under the page's GPL 2.0 statement. The same page calls `geoqueries250` a subset of `geoqueries880` and identifies it as the version originally used in the CHILL paper/dissertation. The separate WASP XML has no clearance from this review.
- **C:** Source documentation is not a legal opinion; the repository's licensing and any publication of derived artifacts need a project-level decision. The page's historical-lineage statement is not a byte-level comparison with an archived 1996 release.
- **U:** No data payload or examples were inspected. Exact row identities, split, label semantics, independent executor, parser implementation, runtime, and H1/H2/H3 remain unresolved/NOT_RUN.

## Decision

Advance only the official Prolog variant to task-design review, subject to GPL 2.0 compliance. Keep the R99 candidate conditional. Do not use the WASP `data/geo-funql/corpus.xml` or ACL/NQG FunQL split files under this clearance. Treat the original 250-example route as too small for a stable modern confirmation without a justified redesign; a fresh 880-example study must be named as the later 880 release, not as a CHILL reproduction. No data retrieval or experiment is authorized by this metadata screen.

## Sources and reproduction

The exact official URLs, response byte counts, hashes, and observations are in [`source_metadata.json`](source_metadata.json). Environment and the metadata-only command are in [`environment.json`](environment.json). `SHA256SUMS` fingerprints the archive files except itself. No paid API, external compute, corpus payload, or third-party mirror was used.
