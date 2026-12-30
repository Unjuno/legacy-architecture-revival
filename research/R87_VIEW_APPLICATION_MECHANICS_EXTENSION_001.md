# R87 View Application finite mechanics extension 001

Registered: 2026-12-10, before running the enumerated extension. Status: **PREREGISTERED / NOT_RUN**. This is a data-free mechanics verification, not an H1, H2, H3, benchmark, or efficiency experiment.

## H / T / D / C / U

- **H:** The R87 provenance-preserving marker runner's candidate-view paths and final project-defined View Application decisions agree with the existing independently coded regex-path/type-lattice oracle over a fixed combinatorial fixture family that extends beyond the 11 hand-authored cases.
- **T:** Reuse the frozen `build_case`, `run_marker_engine`, `oracle_paths`, `oracle_decision`, and `check_case` implementations from `experiments/faustus_r87_view_application/mechanics.py` and `scripts/verify_r87_view_application_mechanics.py`. Enumerate every combination of six frozen view bundles (no view; one repairing view; one non-repairing path-valid view; a general/specific pair; an incomparable pair; two distinct V edges to the same target), violation ∈ {false,true}, D-chain depth ∈ {0,1,2,3}, V direction ∈ {normal,reversed}, D-cycle control ∈ {off,on}, and disconnected dead-end F-edge control ∈ {off,on}. This yields 384 labeled configurations. Do not add or remove configurations after execution begins. No language, templates, models, external corpus or labels are involved.
- **D:** `PASS_FINITE_MECHANICS_EXTENSION` only if all 384 configurations execute, each runtime candidate-path set equals direct regex enumeration, and each final runtime status/view set equals the independent type-lattice decision. Any mismatch is `FAIL_MECHANICS`; any incomplete enumeration or tool failure before all cases finish is `PARTIAL_NOT_RUN_TO_GATE`. Report configuration count and unique input-graph hash count separately because controls can produce intentional duplicate graphs. A pass is limited to this enumerated family.
- **C:** The oracle and runner are independent implementations within the same repository and share the stipulated project semantics; their agreement cannot prove the semantics match Norvig/KODIAK or ordinary language. `build_case` intentionally emits small regular structures, so it may miss arbitrary multigraph/path interactions. The current finite `D` chains/cycles do not cover every possible ontology.
- **U:** This extension measures no text-to-graph quality, H1/H2/H3, model capacity, runtime advantage, or historical cause. Independent human semantics review remains outstanding for any language-level experiment.

## Reproduction boundary

The extension runner and raw JSON output will be committed before execution. The output will record all frozen configuration labels, input graph SHA-256, runtime path-pair count, oracle path-pair count, runtime decision, oracle decision, and mismatch status. Environment metadata and artifact checksums will be archived under `results/r87_view_application_finite_extension_20261210_attempt001/`. Existing R87 results are not overwritten.

## Decision after this check

A PASS supports only wider finite mechanics coverage and does not clear the R98 independent semantic-review gate or authorize generated language data. Next work remains source/rights and independent semantic review for a language task; no H1/H2/H3 claim follows. Overall research objective remains ACTIVE / NOT COMPLETE.
