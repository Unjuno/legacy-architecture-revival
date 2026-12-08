# R80 Bayesian network source asset provenance — attempt 003

**Status:** `INCOMPLETE_SOURCE_AND_RIGHTS_MAPPING`; metadata-only. No BIF/Netica payload or CPT was fetched, and no posterior was reconstructed.

## Question

Can the original Bayesian-network assets underlying QUITE's R80 fit subnetworks be identified and used to independently reproduce the gold query posteriors?

## Findings

The bnlearn repository category pages list candidate BIF files for every source family named in the R80 fit data:

| R80 family | Catalog candidate | Mapping to QUITE subset |
|---|---|---|
| ALARM | `alarm/alarm.bif.gz` | Not established |
| ASIA | `asia/asia.bif.gz` | Not established |
| CHILD | `child/child.bif.gz` | Not established |
| INSURANCE | `insurance/insurance.bif.gz` | Not established |
| MUNIN | `munin4/munin1.bif.gz`, `munin4/munin2.bif.gz`, `munin4/munin3.bif.gz`, `munin4/munin4.bif.gz`, and `munin/munin.bif.gz` | Not established; multiple variants make name-level matching ambiguous |

The QUITE paper identifies BN sources and describes deriving QEs from subnetworks, but the inspected source does not provide a per-subnetwork mapping to these assets or the answer-generation implementation. The bnlearn catalog pages expose a CC BY-SA 3.0 notice for page contents; this audit did not verify that it applies to linked BIF payloads. The separately cataloged BNMA ALARM entry (record 79) explicitly marks its asset CC-BY-SA, but no identity/mapping from that full network to QUITE's `alarm0` was found. It cannot yet serve as a validated reconstruction source.

## Method and limits

`experiments/r80_typed_records/audit_bn_asset_provenance.py` fetched four HTML catalog pages only. Each page's SHA-256, candidate titles, and BIF link paths are in `metadata_audit.json`. Attempts 001 and 002 were invalid parser runs and are retained; attempt 003 fixes the heading parser and identifies five network families. BNMA record 79 was checked as HTML metadata only. No linked asset payload, query, label, answer, or held-out partition was accessed.

This does not establish that the source assets are absent, that the QUITE answers are wrong, or that a historical performance failure was caused by missing representation. It establishes that exact asset identity, downstream rights, and the exact posterior construction convention remain unresolved. No model or hypothesis result follows.

## H / T / D / C / U

- **H:** An authoritative per-subnetwork source mapping plus licensed original BN assets and documented inference conventions will permit independent reconstruction of at least one R80 fit posterior.
- **T:** Obtain a primary source mapping, verify asset-specific reuse rights, then compare source node/state/edge/CPT structure and run the stated query with the documented evidence and subnetwork boundary.
- **D:** `PASS` only if source identity and rights are explicit and all tested posteriors reproduce within a preregistered tolerance; `FAIL` if an authoritative mapping contradicts the candidate or reproduced posteriors disagree; currently `NOT_RUN`.
- **C:** QUITE may have used a derived BN version, altered CPTs, or manually corrected labels; matching a familiar network name is insufficient.
- **U:** The paper says answers were calculated from the underlying subnetworks and manually checked, but exact source versions, per-file rights, subnetwork boundaries, and numeric conventions have not been recovered.

## Reproduction

From repository root:

```bash
python experiments/r80_typed_records/audit_bn_asset_provenance.py --output /tmp/r80_bn_asset_provenance.json
```

The script accesses metadata pages over HTTPS. Network content may change; use the archived page hashes and result for this attempt.

## Next step

Locate primary QUITE subnetwork construction artifacts or contactable source references for each network; separately verify asset-level terms. Do not infer mappings from names alone. If mapping is still unavailable, continue the fit-only target/answer convention audit and record this source reconstruction as blocked, not as evidence of an architecture limit.
