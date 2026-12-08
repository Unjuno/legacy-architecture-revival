# Correction: existing R1 BFS comparison (2026-12-08)

This correction follows the executor audit record committed as `a3f47b9`. That record incorrectly proposed adding a generic BFS comparison without first noticing the existing R1 BFS archive. The repository already contains `research/R1_BFS_BASELINE_PLAN.md`, `experiments/faustus_minimal/bfs_baseline_v2.py`, and `results/faustus_representation_pilot/bfs_baseline_v2_20261203/`.

## Verification

Command: `python scripts/verify_bfs_baseline_v2.py`.

Observed: `PASS: checksums, source input hash, 1,620 records, all search outputs/work, candidate parity, 8 caps, and summary` (exit 0). This verifier independently recomputes the archived results from the pinned synthetic raw graph set.

## Corrected evidence boundary

- Pattern-pruned BFS and marker passing produce matching endpoint and shared-candidate sets on all 1,620 records for the Elaboration/Double-Elaboration query.
- The separate bounded exhaustive path enumerator completes and agrees on 1,612 records; eight reach its preregistered per-graph/origin expansion cap. These capped rows do not support exhaustive exactness.
- No timing was measured. Operation counts are not scope-matched because the BFS routes recognize one path family and marker passing recognizes five.
- The archive is a secondary analysis of already seen synthetic graphs, not independent confirmation, natural-language evidence, or H1/H2/H3 evidence.
- The all-five-property generic search comparison with complete, matched cost accounting remains unrun. This is the only proposed next executor comparison, and it should proceed only if it adds decision value beyond existing R1/R21 audits.

## H/T/D/C/U

- **H:** Re-running the archived verifier reproduces all saved BFS, marker, and bounded-enumeration outputs and identifies exactly the fixed eight caps.
- **T:** Recompute the frozen archive with its current verifier from the repository root; inspect the registered R1 plan and R21 comparison note to delimit workload coverage.
- **D:** Replay passes only when checksums, source hash, all 1,620 records, candidates, capped rows, and summary match; output parity is scoped to the stated query only.
- **C:** The verifier and experiment share implementation assumptions; all inputs are generated and already inspected; marker and BFS route families differ.
- **U:** No wall-time, memory, energy, semantic extraction, or confirmation evidence; source-to-code fidelity remains bounded by the crosswalk.

The earlier wording remains in the immutable commit history; this correction supersedes its next-test recommendation. Overall objective remains ACTIVE / NOT COMPLETE.
