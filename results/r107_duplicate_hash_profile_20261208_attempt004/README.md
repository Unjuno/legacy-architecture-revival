# R107 duplicate collection stress profile — attempt 004

**Status:** temporary mechanics stress fixture only. No registered graph, label, model, or task data was created. This is not an estimate of natural duplicate rates.

## H / T / D / C / U

- **H:** The independent duplicate scanner finds role-preserving isomorphs in a small collection and charges exact VF2 on WL-colliding candidates.
- **T:** Build 24 temporary sparse records from hand-authored auditor mechanics fixtures: 12 copies and deterministic node relabelings, then run the complete WL-bucket plus exact-isomorphism duplicate scanner.
- **D:** All 24 records share one WL key; all 276 candidate pairs are exact isomorphs. WL computation took 0.185 s (129.7 records/s); the complete `duplicate_pairs` call took 2.429 s on this run. The result is a deliberately duplicate-saturated stress case, not a resource pass.
- **C:** A single fixture family creates maximal WL bucket occupancy and maximal duplicate success; non-isomorphic collisions, unrelated graphs and dense records may behave differently.
- **U:** 24 records, one synthetic topology, one host/software stack, no repeated timing distribution, and no realistic collection. NetworkX 3.7 warns that directed WL hashes changed at v3.5; hashes remain only a prefilter.

## Reproduction and interpretation

`report.json` archives the raw measurements. A copy of the fixture-assembly logic is included in `source/profile.py` and hash-bound by `SOURCE_SNAPSHOT_SHA256SUMS`. The run is exploratory; `duplicate_pairs` includes construction overhead and is not isolated VF2 timing. Attempt 005 should add non-isomorphic records and a changed-label control, and measure full collection processing across repeated runs. Do not infer the R107 dataset's expected collection cost from this result.
