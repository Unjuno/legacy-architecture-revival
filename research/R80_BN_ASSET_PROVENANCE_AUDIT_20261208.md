# R80 BN source asset provenance audit (2026-12-08)

## Research question

Can the source Bayesian networks for QUITE's R80 fit subnetworks be identified, legally reused, and executed to independently reproduce fit-query posteriors?

## Evidence gathered

The QUITE paper (Schrader et al., 2024, DOI [10.18653/v1/2024.emnlp-main.153](https://doi.org/10.18653/v1/2024.emnlp-main.153)) says QE answers were calculated from the underlying subnetworks (§3.3.2), and that QE pairs were manually checked/corrected (§3.4). The inspected pinned repository loader copies answer values and aligns `.pl` targets; it does not expose the answer-generation or normalization implementation. No per-subnetwork-to-source-file mapping was found in the inspected paper/repository material.

Metadata-only inspection of bnlearn repository category pages identified likely family-level BIF candidates for ALARM, ASIA, CHILD, INSURANCE, and MUNIN. MUNIN has several candidate versions. The catalog marks its page contents CC BY-SA 3.0, but the audit did not verify that statement as an asset-level license for linked BIFs. The bnlearn R package's GPL license is not evidence of terms for separate repository downloads.

BNMA's individual ALARM entry (record 79) states CC-BY-SA for its Netica DNE asset and cites Beinlich et al. (1989). It is not established that this is the exact network/version or subnetwork used for QUITE `alarm0`. No other exact BNMA matches were found in the metadata search. No external network asset payload was fetched.

## Assessment

The original metadata-only screen's disposition was `INCOMPLETE_SOURCE_AND_RIGHTS_MAPPING`, not a negative posterior reproduction result. Names alone cannot bind a source asset to a derived subnetwork. The BNMA record-79 follow-up below has an explicit asset-level license and supports a strong candidate comparison, but the exact QUITE-to-source mapping remains unconfirmed. No posterior-label replay against a source BN has yet been completed.

A separate public-history screen enumerated the official QUITE repository's single branch, five commits, zero PRs, and the code paths present in every public commit tree. It found no separate BN/subnetwork constructor or source map; the tracked `_generate_examples` implementation is the released dataset reader, not the network generator. This narrows the reproducibility gap to unpublished/external author artifacts but does not rule them out. See [history audit attempt 001](../results/quite_upstream_history_20261208_attempt001/README.md).

### Follow-up: BNMA ALARM structural candidate comparison

A later fit-only comparison obtained BNMA record 79's explicitly CC-BY-SA ALARM DNE asset (Netica export; SHA-256 `20fee777c7679b74ee77e37bafd677d2da621b0bae476296e4e5b15f338b6f94`) and compared it to the already archived QUITE `alarm0` train split (SHA-256 `c5e57edb750d9103b89753e08c495d35beec595643afb289b39b4ceba9a88f9d`). The seven mapped nodes have matching parent structures, and 146/150 CPT scalar cells agree within 1e-12. The four differences are the three `MINVOLSET` prior cells and `PRESS=ZERO` for `INTUBATION=NORMAL, KINKEDTUBE=TRUE, VENTTUBE=LOW`. Every parent of those seven nodes is also among the seven, so this candidate subnetwork is parent-closed and does not require marginalizing any outside parents. That makes BNMA record 79 a strong structural/parameter candidate, but not an authoritative mapping because QUITE publishes no per-subnetwork source manifest. The mismatches are not attributed to Appendix E; in particular, no root-cut marginalization is required for this candidate. Full result and reproduction script are in [attempt 001](../results/r80_alarm0_bnma_candidate_20261208_attempt001/README.md).

An exact enumeration of the candidate's seven-node BN against all 18 pinned QUITE `alarm0` fit QE labels then matched 14/18 under the official relative tolerance. The four misses are indices 2, 7, 10, 15. A post-hoc diagnostic that replaces only the candidate `MINVOLSET` root prior with the visible fit target prior reaches 17/18, leaving index 2 unmatched. That same index is discrepant in the fit ProbLog replay (0.246688832 vs stored gold 0.2486338). This is consistent with a source/target prior difference explaining three candidate discrepancies and a separate unresolved stored-label issue; it does not prove BNMA #79 is the official source or explain how QUITE produced the label. This exploratory comparison is fit-only and does not test architecture efficacy. See [posterior replay attempt 002](../results/r80_alarm0_bnma_candidate_20261208_attempt002/README.md).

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

### Follow-up: QUITE's declared ALARM source pool (2026-12-08)

A direct source review of the primary EMNLP paper confirms §3.2 (p. 2637) lists both the bnlearn library and the BNMA BN repository as QUITE's source repositories; Appendix E (p. 2649) gives only a general subnetwork example, not a per-subnetwork asset map. The official Hugging Face dataset card's “Source Data” section likewise names bnlearn and BNMA and records permission from bnlearn author Marco Scutari. These statements confirm both repositories are in the declared source pool but do not assign the `alarm0` subnetwork to either file.

The bnlearn full-network ALARM BIF and BNMA record-79 DNE were independently compared at all nodes: 37/37 node structures and 752/752 scalar probability entries match exactly after state and parent-order alignment. Thus the two examined files are equivalent to one another; this comparison alone does not identify the QUITE source or explain its fit-cell differences. The author may still have changed or derived the QUITE subnetwork, and no mapping artifact was found in the public repository/history/release channels. See [cross-check attempt 001](../results/r80_bnma_bnlearn_alarm_crosscheck_20261208_attempt001/README.md) and [source-list confirmation attempt 001](../results/r80_quite_alarm_source_list_confirmation_20261208_attempt001/README.md).

The Hugging Face page fetch returned embedded dataset-viewer examples labelled `train`; those examples were incidental to reading the source statement and were not used for inference, scoring, or mapping. The returned excerpt contained training rows only; no validation/test content was retrieved. This is a bounded source-provenance update, not a fit-label correction, H1/H2/H3 result, or historical-cause finding.

**Updated boundary:** candidate ALARM asset identity is strongly corroborated across both declared public source repositories; exact `alarm0` derivation, post-download edits, and the cause of the four fit differences remain `UNCERTAIN`.

### Addendum: ALARM is not a unique CPT parameterization (2026-12-08)

The earlier phrasing “canonical ALARM distribution” and any inference that the four fit-cell differences could not arise from source choice were too broad. The BNMA DNE and bnlearn BIF equality is a result about those two examined files only. Cheng, Bell & Liu (1997), §4, explicitly describe three ALARM versions with the same structure but different probability distributions; Heckerman's 2000 first-person UAI-list message also describes at least three versions. A limited inspection of Norsys's publicly downloadable `ALARM.dnet` found a MinVolSet prior of `(0.01, 0.98, 0.01)`, distinct from the matching BNMA/bnlearn pair `(0.05, 0.90, 0.05)` and QUITE fit target `(0.025, 0.95, 0.025)`. The Norsys file is not redistributed because no asset-specific license was found. Sources, exact hashes, and limits are in [variant screen attempt 001](../results/r80_alarm_parameterization_variant_screen_20261208_attempt001/README.md).

Accordingly, do not interpret the BNMA/bnlearn cross-check as establishing a uniquely canonical ALARM CPT or excluding source-version differences as an explanation of the QUITE prior. The exact QUITE source version remains unknown. The PRESS target/source discrepancy and QE2 gold discrepancy remain unresolved; neither is now classified as a demonstrated transcription error. This narrows earlier hypotheses rather than proving a particular alternative version. No labels were edited, and no H1/H2/H3, efficiency, or historical-cause claim follows.
