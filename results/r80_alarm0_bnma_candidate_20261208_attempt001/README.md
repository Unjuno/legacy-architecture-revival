# R80 ALARM/alarm0 vs licensed BNMA candidate — attempt 001

**Status:** `STRONG_STRUCTURAL_CANDIDATE_MATCH; FOUR_CPT_CELL_DIFFERENCES; EXACT_UPSTREAM_MAPPING_UNCONFIRMED`. This is an exploratory fit-only data-source comparison, not an H1/H2/H3 result.

## Hypothesis and test

- **H:** QUITE `ALARM/alarm0` may be a seven-node, parent-closed subnetwork of BNMA Alarm record 79.
- **T:** Bind each fit target variable to a candidate BNMA node, then compare node state sets, all parent structures, and every CPT cell against the already archived 583-row train artifact. Only the 39 `alarm0` premise rows are used for this candidate.
- **D:** Exact source mapping would require an authoritative source/subnetwork manifest plus full parent/CPT agreement. This exploratory result is recorded as a candidate match if topology is exact and nearly all CPT cells match; discrepancies are reported rather than normalized away.
- **C:** BNMA's Alarm may be a closely related version rather than the exact asset used by QUITE; the four differences may reflect changed source parameters, corruption/transcription, or a mistaken mapping.
- **U:** No official per-subnetwork mapping or construction code is available, so identity and cause remain unresolved.

## Source and rights

Candidate asset: BNMA record [79: Alarm](https://www.abnms.org/bn/79), original Netica `.dne`, author/citation listed as Beinlich et al. (1989), *The ALARM monitoring system: A case study with two probabilistic inference techniques for belief networks*. The record explicitly labels the asset `CC-BY-SA` and links to [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/). The downloaded candidate has SHA-256 `20fee777c7679b74ee77e37bafd677d2da621b0bae476296e4e5b15f338b6f94`; its file header says it was exported at Monash University with Netica 5.12 on 2013-12-18. The raw asset is not included in this repository. Asset details and attribution are in `source_metadata.json`.

QUITE train artifact: `results/r80_quite_h1_schema_archive_20261206_r2/train.jsonl`, SHA-256 `c5e57edb750d9103b89753e08c495d35beec595643afb289b39b4ceba9a88f9d`, matching the archived manifest. The candidate comparison is derived from both cited sources; this result/report excerpt is released under CC BY-SA 3.0 for the BNMA-derived comparison and includes source attribution. It does not redistribute the source network file.

## Findings

- The candidate BN has 37 nodes; the fit subnetwork uses seven: `MINVOLSET`, `VENTMACH`, `DISCONNECT`, `VENTTUBE`, `INTUBATION`, `KINKEDTUBE`, and `PRESS`, mapped to fit predicates `minvolset`, `ventilatormachine`, `ventilatordisconnected`, `ventilatortube`, `intubation`, `kinkedtube`, and `pressure`.
- All seven node parent structures match. State labels match after deterministic naming correspondence (`ESOPHAGEAL` ↔ `esophagus`, and Boolean `TRUE/FALSE` ↔ positive/negated facts).
- All seven nodes are parent-closed within this selected set. The fit target retains the candidate BN's complete parent set for every selected node; thus this candidate `alarm0` derivation does not cut any edge into a selected node and requires no root-CPD marginalization.
- Of 150 scalar CPT cells, 146 match within `1e-12`. The four differences are: three `MINVOLSET` root-prior cells (fit: LOW 0.025, NORMAL 0.95, HIGH 0.025; candidate: 0.05, 0.9, 0.05) and `PRESS=ZERO` for `INTUBATION=NORMAL, KINKEDTUBE=TRUE, VENTTUBE=LOW` (fit 0.5, candidate 0.05). The latter is the previously source-verified “ZERO in 5 cases” vs `0.5` text/target anomaly and makes that target AD mass 1.45.

The 7/7 topology match and 146/150 exact-cell agreement are strong evidence that this is the same ALARM network family and a likely source candidate. They do not prove BNMA record 79 is the exact source QUITE used. The `MINVOLSET` prior difference is distinct from the single known PRESS-cell discrepancy. Neither discrepancy is attributed to Appendix E or a specific historical construction step. Since the candidate subnetwork is parent-closed, the Appendix E marginalization expression is not needed for this subnetwork if the mapping is right.

For the PRESS cell, BNMA's candidate value 0.05 agrees with the sentence's “5 in 100” while the official fit target records 0.5. This makes a target-side decimal transcription error likely for that cell, conditional on the candidate mapping; it is not proof of the exact upstream source version. The MINVOLSET text and target agree with each other at 0.95/0.025/0.025, unlike this BNMA candidate's 0.9/0.05/0.05.

No posterior answer was recomputed from the DNE asset; no dev/confirmation/test data, model training, runtime, or efficiency was evaluated. This is not a causal audit of previous architecture failures.

## Reproduction

Download the explicitly licensed source asset from BNMA record 79 and verify its SHA-256 above, then run:

```bash
python scripts/audit_quite_alarm0_bnma_candidate.py \
  --dne-file /path/to/bnma_alarm79.dne \
  --fit-jsonl results/r80_quite_h1_schema_archive_20261206_r2/train.jsonl \
  --output /tmp/alarm0_bnma_comparison.json
```

The script verifies both input hashes and writes the per-node parent/CPT comparison. If either source file changes, the script fails closed.

Executed with Python 3.12.14 on x86_64; this is a deterministic file parsing/comparison check, not a hardware performance benchmark.

## Next step

Find an authoritative QUITE source-to-subnetwork map or construction artifact. Then reproduce ALARM fit QEs from the licensed source asset with a preregistered numeric tolerance and only after the mapping is confirmed. Keep the four parameter differences visible; do not silently patch targets.

### Addendum: source-version qualification (2026-12-08)

The earlier sentence calling a target-side decimal transcription error “likely” is stronger than current source attribution supports. The paired QUITE sentence and target visibly disagree, but historical ALARM sources document multiple same-structure parameterizations and the exact QUITE version is unknown. BNMA's 0.05 value agrees with the text, yet does not prove it was the source used. Treat this as a fit annotation inconsistency with unresolved cause; the original observed values and comparison remain unchanged. See the [variant screen](../r80_alarm_parameterization_variant_screen_20261208_attempt001/README.md).
