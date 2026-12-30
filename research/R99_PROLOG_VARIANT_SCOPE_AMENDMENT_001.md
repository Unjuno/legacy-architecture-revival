# R99 amendment 001: official Prolog variant scope

Date: 2026-12-07. Status: **SOURCE/RIGHTS METADATA PREFLIGHT PASS FOR THE OFFICIAL PROLOG FILES ONLY; NO PAYLOAD ACCESSED.** This narrows the R99 candidate and supersedes the assumption that every useful GeoQuery variant must use the separately hosted WASP XML.

## H / T / D / C / U

- **H:** The official UT Austin Prolog-format GeoQuery variant has an explicit source-stated reuse license and a documented relationship to the historical 250-example CHILL set, allowing a future candidate design to avoid the separately distributed WASP XML whose license scope is not explicit in the reviewed notices.
- **T:** Read the official UT Austin GeoQuery data page, WASP User's Manual, and Geoquery FunQL documentation without opening corpus payload. Record exact URLs, byte counts, and SHA-256 hashes. Compare the source-stated list of licensed files with the files required by each candidate path.
- **D:** PASS only if the official page explicitly states a license and names the needed files, and the historical subset relation is stated. Result: the UT page says the listed Prolog-format `geobase`, `geoqueries880`, `geoqueries250`, and `geoquery` data are made available under GPL 2.0; it identifies `geoqueries250` as a subset of `geoqueries880` and the version originally used in the 1996 paper/dissertation. This clears the source-stated terms gate for those named files, subject to complying with GPL 2.0. It does not clear the separate WASP XML.
- **C:** The metadata is authoritative source documentation, not a legal opinion. A public research repository still needs a decision about licensing its own code and any distributed derived artifacts. The page's lineage statement does not compare row bytes with an archived 1996 release.
- **U:** No utterance, logical-form label, Prolog data, XML corpus, or example payload was fetched or inspected. No source-row identity, split, semantic parser, executor, H1/H2/H3 result, or historical reproduction is established.

## Candidate handling

For any future R99 study, use only the official Prolog files named on the UT page unless a separate source-level terms review clears another variant. Do not use the WASP `data/geo-funql/corpus.xml` or ACL/NQG FunQL split manifests under this amendment. If using `geoqueries250`, describe it as the official subset source-stated as originally used for CHILL; do not claim a byte-identical reproduction of the 1996 corpus without row verification. Its historical 225/25 × 10 protocol has only 25 test examples per split and dependent resampling; it may be suitable for historical comparison but not a stable modern confirmation without a separately justified design. If using `geoqueries880`, any fresh split and result must be labeled as the later official 880-example release, not as the 250-example CHILL experiment.

The candidate remains **conditional**. The amendment only advances one source/rights branch to task design. It does not authorize data retrieval, corpus inspection, model fitting, or publication of transformed data. The source-page fingerprints and review summary are in [the metadata archive](../results/geoquery_prolog_scope_preflight_20261207_r1/README.md).
