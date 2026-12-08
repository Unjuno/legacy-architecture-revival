# BNMA vs bnlearn ALARM asset cross-check — attempt 001

**Status:** `PASS_CANDIDATE_ASSET_EQUIVALENCE`; both full-network assets agree exactly after explicit state and parent-order alignment. The mapping from QUITE `alarm0` to either asset remains unconfirmed.

## H / T / D / C / U

- **H:** The BNMA record-79 DNE candidate is the same ALARM network as the separately distributed bnlearn repository BIF.
- **T:** Parse both 37-node assets; align nodes by name, states case-insensitively, and CPD parent axes by name; compare all CPD cells in float64.
- **D:** Pass if node sets, state sets, and parent sets match and all 752 probability cells differ by at most `1e-12`; otherwise fail.
- **C:** The two distributions may share an upstream network file or lineage, so this is cross-distribution consistency, not fully independent validation against the original author's private files. Exact CPT matching does not show which network QUITE used.
- **U:** The source-to-subnetwork map and origin of QUITE's four differing fit CPT cells are still unknown. This audit does not diagnose the QE2 gold discrepancy.

## Result

All **37/37 node structures** and **752/752 scalar CPT entries** match exactly (maximum absolute difference 0). No labels were repaired. BNMA's source asset SHA-256 is `20fee777c7679b74ee77e37bafd677d2da621b0bae476296e4e5b15f338b6f94`; the decompressed bnlearn BIF SHA-256 is `701e6c561f71b55669070c29614f0724b761289aa2c4a35bcc97b638ee881fa2`.

The official bnlearn repository identifies ALARM as 37 nodes, 46 arcs, and 509 free parameters, attributes the network to Beinlich et al. (1989), and marks repository contents CC BY-SA 3.0. The archived `alarm.bif` is from `https://www.bnlearn.com/bnrepository/alarm/alarm.bif.gz` (compressed SHA-256 `f5860caa7137b5817e0c4f169cce0f1451ce6c246b96f5ce4fb4a8167993be29`), extracted into this result folder. Citation: I. A. Beinlich, H. J. Suermondt, R. M. Chavez, and G. F. Cooper, “The ALARM Monitoring System: A Case Study with Two Probabilistic Inference Techniques for Belief Networks,” AIME 1989, DOI [10.1007/978-3-642-93437-7_28](https://doi.org/10.1007/978-3-642-93437-7_28). Attribution and share-alike terms apply to the BIF asset.

This establishes exact agreement between these two examined ALARM assets only; it does not establish a unique or canonical ALARM parameterization. Later source review documents multiple historical same-structure ALARM versions with different probabilities. The mapping to QUITE `alarm0` remains unknown, and the four fit-cell differences could reflect version choice, transformation, or annotation; see the [variant screen](../r80_alarm_parameterization_variant_screen_20261208_attempt001/README.md). This is provenance/asset integrity only, not H1/H2/H3, runtime efficiency, a benchmark, or evidence for a historical failure cause.

## Reproduction

```bash
python scripts/compare_alarm_bnma_to_bnlearn_bif.py \
  --bif-file results/r80_bnma_bnlearn_alarm_crosscheck_20261208_attempt001/alarm.bif \
  --dne-file /path/to/bnma_alarm79.dne \
  --output /tmp/bnma_bnlearn_alarm_comparison.json
```

The script hash-checks both source assets before parsing. Environment: Python 3.12.14, NumPy 2.3.5, CPU float64. `comparison.json` records node-level counts; `alarm.bif` is retained under the cited CC BY-SA 3.0 terms. The BNMA DNE can be fetched from record 79 at `https://www.abnms.org/bn/79` and is not duplicated here.
