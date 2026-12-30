# R107 design draft amendment 015: exhaustive tiny-graph oracle parity

Status: **pre-data implementation audit; no R107 dataset or model output used.** This adds bounded exhaustive mechanics evidence to the earlier 27 single-path fixtures. It does not claim independent semantic gold or satisfy the pending external source-review gate.

## H / T / D / C / U

- **H:** The independent closure-based auditor and regex-position oracle agree on accepted path halves and Table-3 candidate vectors for every graph in the enumerated small-graph domains.
- **T:** Enumerate every directed labeled non-self fact subset on four nodes up to three facts and on three nodes up to four facts; evaluate all marker-to-target candidates in each role setup. Compare both the full accepted-half set and every six-bit candidate vector.
- **D:** All 128,981 enumeration cases match; 191,250 candidate vectors agree, with zero mismatches. `results/r107_small_graph_oracle_parity_20261208_r1/parity.json` contains the full counts, source hashes, exact target commit, and reproduction metadata. This is `PASS_EXHAUSTIVE_TINY_GRAPH_PARITY` for the bounded mechanics question only.
- **C:** The implementations use distinct path algorithms and do not import one another, but deliberately share the same Norvig Table-2/Table-3 transcription. A common specification error would survive parity. Bounded tiny graphs cannot establish generator correctness, full-size resource behavior, semantic acceptance, or representativeness.
- **U:** Longer path combinations, full generator-to-auditor provenance over actual generated rows, density-specific noise effects, and external review remain untested. The 27 full D* path fixtures cover supported single-pattern lengths but not every interaction among properties in large graphs.

## Interpretation and next step

This materially expands algorithmic parity evidence beyond 27 simple path-only fixtures, including exhaustive tiny branching/cyclic graph structures within the stated edge bounds. It does **not** close the exact-commit independent-review requirement, validate the task's semantics, or authorize seed assignment/data generation. Next resolve source-review findings, then freeze the complete design and report the outstanding large-graph limits before registering clean splits.

See [parity result](../results/r107_small_graph_oracle_parity_20261208_r1/README.md), [runner](../scripts/check_r107_small_graph_oracle_parity.py), and [frozen source code](../experiments/faustus_r107/auditor.py) / [oracle](../experiments/faustus_r107/contracts.py). Overall objective remains **ACTIVE / NOT COMPLETE**.
