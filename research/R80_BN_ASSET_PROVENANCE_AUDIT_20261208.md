# R80 BN source asset provenance audit (2026-12-08)

## Research question

Can the source Bayesian networks for QUITE's R80 fit subnetworks be identified, legally reused, and executed to independently reproduce fit-query posteriors?

## Evidence gathered

The QUITE paper (Schrader et al., 2024, DOI [10.18653/v1/2024.emnlp-main.153](https://doi.org/10.18653/v1/2024.emnlp-main.153)) says QE answers were calculated from the underlying subnetworks (§3.3.2), and that QE pairs were manually checked/corrected (§3.4). The inspected pinned repository loader copies answer values and aligns `.pl` targets; it does not expose the answer-generation or normalization implementation. No per-subnetwork-to-source-file mapping was found in the inspected paper/repository material.

Metadata-only inspection of bnlearn repository category pages identified likely family-level BIF candidates for ALARM, ASIA, CHILD, INSURANCE, and MUNIN. MUNIN has several candidate versions. The catalog marks its page contents CC BY-SA 3.0, but the audit did not verify that statement as an asset-level license for linked BIFs. The bnlearn R package's GPL license is not evidence of terms for separate repository downloads.

BNMA's individual ALARM entry (record 79) states CC-BY-SA for its Netica DNE asset and cites Beinlich et al. (1989). It is not established that this is the exact network/version or subnetwork used for QUITE `alarm0`. No other exact BNMA matches were found in the metadata search. No external network asset payload was fetched.

## Assessment

Current disposition is `INCOMPLETE_SOURCE_AND_RIGHTS_MAPPING`, not a negative posterior reproduction result. Names alone cannot bind a source asset to a derived subnetwork. Neither the catalog page license nor the paper authors' permission acknowledgment establishes downstream rights for every linked file. Consequently no asset-level structural comparison or posterior replay is justified yet.

This audit does **not** prove that historical QUITE labels are incorrect, that the original network is unavailable, or that a representation deficit caused earlier performance limits. Historical causal attribution remains separate from any future modern experiment.

## H / T / D / C / U

- **H:** An authoritative mapping, asset-specific reuse rights, and the exact inference convention can enable independent reproduction of R80 fit posteriors.
- **T:** Bind a named QUITE subnetwork to an original version; verify rights; compare nodes/states/edges/CPTs and subnetwork boundary; then execute fit queries with the documented evidence.
- **D:** `PASS` requires an explicit source/rights chain and posterior agreement under a tolerance preregistered before querying. `FAIL` requires a verified mapping whose reproduced answer contradicts the archived target. Current status: `NOT_RUN`.
- **C:** QUITE may use a derived network, changed parameters, evidence conventions, or manual corrections; a family-name match is insufficient.
- **U:** Exact source version, mapping, asset rights for most families, subnetwork boundary, and numeric convention remain unknown.

The detailed archived attempt, source-page hashes, method, limitations and reproduction command are in [attempt 003](../results/r80_bn_asset_provenance_20261208_attempt003/README.md). Parser failures in attempts 001–002 are retained and labeled invalid; attempt 003 corrected the parser. No hypothesis H1/H2/H3 was tested.

## Next action

Search primary construction artifacts and source references for a per-subnetwork mapping, then verify each source file's terms before downloading. Meanwhile continue R80 fit-only label convention audit using already archived files; no fresh task split or model fit should depend on unresolved labels.
