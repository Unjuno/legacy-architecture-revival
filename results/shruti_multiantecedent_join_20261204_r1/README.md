# SHRUTI multi-antecedent bank-matching r1

Status: **MATCH_AUDIT_PASS** and **JOIN_OPERATION_PASS** for the registered synthetic matching diagnostic only. It is not a runtime benchmark, full SHRUTI implementation, H1/H2 result, confirmatory H3 result or historical-cause test.

## Registered comparison and result

The 150-cell design varied antecedent count `m={2,3,4}`, bank capacity `k={1,2,3,4,5}`, five seeds, and sparse/dense join strata. Each premise held exactly k unique three-argument records. The exhaustive method enumerated every k-way bank tuple; the indexed method built per-antecedent hash indexes and extended only compatible partial tuples. Both methods returned identical exact derivation IDs and projected conclusions in every cell.

Both registered operation gates pass:

- Sparse: **45/45** eligible cells pass. Each has one compatible derivation. For `m≥2,k≥3`, the Cartesian matcher visited 6,140 full bank tuples across cells, while the indexed join extended 90 partial tuples. Those are different operation categories; index construction (360 bank rows) and 225 lookup probes are reported separately and are not converted to a speedup.
- Dense: **75/75** cells return all `k^m` valid derivation identities. Across dense cells, this is 6,295 derivations. The indexed join cannot avoid producing the complete output set.

The finding is consistent with the 1992 report's source-described `O(k^m)` cross-bank structure for the obvious multi-antecedent implementation. It does not establish a lower bound: the modern indexed join uses a different data structure and its index-build cost is not included in a timed comparison. No wall-time result is interpreted; the 0.055 s runtime and 33,840 KiB peak RSS are descriptive single-process measurements only.

## Verification and preserved audit attempts

The final independent verifier regenerated all 150 cells, rebuilt the derivation sets using backtracking and an independently coded indexed join, checked operation counters, verified all four raw-file hashes, and reports `MATCH_AUDIT_PASS`, zero failures. The final operation gates report 45/45 sparse and 75/75 dense passes.

Two earlier audit records remain beside the final record and are intentionally preserved. The initial verifier counted the Cartesian scanner's equality comparisons using its recursive reference traversal, which pruned failed prefixes and therefore counted a different procedure. The first correction derived the full scanner count from compatible-prefix cardinalities, but also mistakenly compared that scanner counter with the recursive oracle's distinct counter. `verification.json` and `verification_corrected.json` retain both failed audit attempts; `verification_final.json` is the passing audit. The experiment inputs, runner outputs, thresholds and raw `SHA256SUMS` were not changed. `ANALYSIS_SHA256SUMS` covers the reports and all audit records.

## Reproduction

Runner source commit: `5bff5a6ee0f4be7e545d130ac5a2ea89f9b93a86`. Final verifier commit: `ca84f71ed256be01a47cbb61f475828d16a1b7ff`.

```bash
python experiments/shruti_cm5/multiantecedent_join.py \
  --run results/shruti_multiantecedent_join_20261204_r1 \
  5bff5a6ee0f4be7e545d130ac5a2ea89f9b93a86
python scripts/verify_shruti_multiantecedent_join.py \
  --run results/shruti_multiantecedent_join_20261204_r1 \
  --output verification_final.json
```

Protocol and source limits: [`research/R3_SHRUTI_MULTIANTECEDENT_JOIN_PLAN.md`](../../../research/R3_SHRUTI_MULTIANTECEDENT_JOIN_PLAN.md). Primary source: Mani & Shastri (1992), [University of Pennsylvania report](https://repository.upenn.edu/cis_reports/376), §6.
