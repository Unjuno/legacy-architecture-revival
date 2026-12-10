# ALARM parameterization variants — attempt 001

**Status:** `PASS_HISTORICAL_VARIANT_EVIDENCE / QUITE_VERSION_UNRESOLVED`. This is a source audit, not an architecture experiment.

## H / T / D / C / U

- **H:** ALARM's name and graph structure do not uniquely identify its probability tables; therefore a mismatch with one candidate cannot by itself establish a transcription error.
- **T:** Check primary/historical source statements about ALARM versions and inspect a publicly downloadable Norsys ALARM file's stated MinVolSet root distribution, without redistributing the file.
- **D:** Pass for existence of multiple parameterizations if a primary source explicitly distinguishes versions by probability distributions and a separately inspectable artifact shows a distinct probability vector. Exact mapping to QUITE requires a source manifest or an exact source match.
- **C:** Historical statements may refer to related releases, while the downloaded Norsys artifact may not be one of the cited versions; a single differing prior does not identify all CPT differences.
- **U:** Which version QUITE used for `alarm0`, whether its fit values were transformed/edited, and whether any version explains the PRESS cell or QE2 remain unknown.

## Evidence

1. Cheng, Bell & Liu (1997), “An Algorithm for Bayesian Belief Network Construction from Data,” [PMLR R1](https://proceedings.mlr.press/r1/cheng97a.html), §4 (paper [PDF](https://proceedings.mlr.press/r1/cheng97a/cheng97a.pdf)). The authors describe three ALARM versions with the same structure but different probability distributions, associating them with Norsys, Heckerman, and Cooper/Herskovits sources. This is direct published evidence that the graph name/structure alone does not select a parameterization.
2. David Heckerman, contemporaneous first-person [UAI list message (2000)](https://web.engr.oregonstate.edu/~dambrobr/uai-archive-00-01/0107.html), also states that at least three same-structure ALARM versions had different probabilities and distinguishes the Cooper/Herskovits, Heckerman/Geiger/Chickering, and later Ergo versions. This is correspondence, not a primary paper.
3. Norsys [network library](https://www.norsys.com/networklibrary.html) describes its files as available to view or download; its [public directory](https://www.norsys.com/downloads/netlib/) lists `ALARM.dnet`. The file was fetched transiently for inspection, not retained or redistributed (31,848 bytes; SHA-256 `058208ff8893adfae179ab7a3009f8c37a15560706ffe22d41870a34364b6079`). Its header says Netica created it on 1997-02-28 and cites Beinlich et al. (1989). Its MinVolSet states Low/Normal/High have probabilities `(0.01, 0.98, 0.01)`.
4. The previously compared BNMA record-79 and bnlearn ALARM files agree exactly with each other (37 nodes, 752 CPT entries), but their MinVolSet prior is `(0.05, 0.90, 0.05)`. QUITE's fit `alarm0` target prior is `(0.025, 0.95, 0.025)`. These three distinct observed vectors reinforce that “ALARM” is not a unique CPT specification.

The Norsys site provides no explicit asset reuse license in the inspected pages. The DNET was not committed or redistributed; its hash and a limited factual observation are recorded for auditability. “View or download” is not treated as a license.

## Interpretation

The previously reported equality of BNMA and bnlearn assets remains valid for those two particular files. It does not establish a unique or canonical ALARM parameterization, nor rule out another historical version as an explanation for the QUITE prior. The Norsys prior differs from QUITE's fit prior, so it does not identify the exact source either. The PRESS cell and QE2 differences remain unresolved; no transcription-error diagnosis is established by this audit. Historical version diversity is now supported, but the identity of the QUITE source and any historical failure cause remain unproven.

No benchmark payload beyond previously used fit artifacts was opened; no models or inference experiments were run; no labels were changed. This does not test H1, H2, H3, or efficiency.

## Reproduction / environment

Source claims can be checked at the links above. The transient DNET observation was obtained by downloading the public Norsys directory's `ALARM.dnet` into a temporary file, recording byte size/hash, and reading the header and MinVolSet block; the asset itself is intentionally not part of this repository. No numeric measurement here is an architecture performance measurement.
