# R102 attempt 002 prefix-target mechanics fixture

Date: 2026-12-07. Status: **PASS — data-free mechanics only**.

## Scope

Checked the planned cumulative prefix labels for R102 attempt 002 before any attempt-002 graph generation. A hand-built 43-node/42-edge fixture covers all five Table-2 properties, zero-to-two `D*` edges, a repeated `D` cycle, duplicated input edges, an unmatched marker, and an Elaboration witness that requires 21 edge traversals. The long witness confirms the auxiliary horizon does not truncate the exact full target.

The prefix writer propagates reachable `(node, DFA state)` pairs using the nine-state M0 table. An independent regex-position BFS computes shortest accepted-path lengths from the five Table-2 patterns. Across steps 1–15, all cumulative prefix sets match exactly; the full M0 output also matches the independent regex oracle. The step-15 prefix is correctly a subset of the full closure on this fixture. The prefix-training view and endpoint model produce identical final logits for matched initial weights at K=8 and K=16; matched seed initialization is identical, and the learned route passes node-relabeling equivariance on the fixture. Separate subprocess probes confirm training fails closed on any path containing `confirmation`, and confirmation inference fails closed on target-path opens.

Reordering the origin dictionary also reorders logits without changing each marker's result, confirming marker-origin alignment in the batched route.

The fixture also forces the trainer past its aggregate deadline before its first epoch; it preserves the initial checkpoint and skips threshold selection and development timing, as required by Amendment 003.

This does not validate attempt-002 corpus generation, training, input privacy, performance, H3, the auxiliary-supervision hypothesis, or any historical-cause claim. No RAMS data, prior R102 confirmation labels, attempt-001 graphs, or attempt-001 model outputs were used.

## Reproduction

From the repository root:

```sh
python -m scripts.verify_r102_prefix_targets --out results/r102_attempt002_prefix_fixture_20261207_r1/prefix_fixture_report.json
```

The canonical report and source hashes are in `prefix_fixture_report.json` and `SHA256SUMS`. The verifier deliberately compares two distinct implementations and never reads a benchmark archive.
