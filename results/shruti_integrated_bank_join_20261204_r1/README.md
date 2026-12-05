# SHRUTI integrated phase/bank/join mechanics r1

Status: **MECHANICS AUDIT PASS**. This finite simulator check does not establish a faithful SHRUTI circuit, efficiency advantage, H1/H2/H3, or any historical failure cause.

## Question and decision

The preregistered question was whether a small executor combining injective phase/entity IDs, bounded per-predicate banks, duplicate suppression, deterministic allocation/overflow, and the primary-source two-antecedent join pattern reproduces its registered semantics and an independent declarative least-fixed-point oracle when banks have sufficient capacity.

- **H:** Full-capacity execution agrees exactly with an independently implemented set-based closure; under bounded FIFO semantics every bounded result/event is independently reproducible.
- **T:** Five fixed seeds; domain sizes 3–6; sparse, duplicate/reconvergent, and dense strata; capacities 1, 2, 3, 4, 6, and n²; exhaustive target-tuple queries.
- **D:** Independent verifier must regenerate all 360 cells, check all 38,880 query rows, compare full-capacity closures, validate bounded events/predictions, and verify hashes.
- **C:** Simulator and oracle share the positive-rule theory but not execution code. FIFO and lowest-free-bank allocation are project conventions, not source-specified neuronal arbitration.
- **U:** Tiny generated finite-domain mechanics do not imply language performance, scalability, timing, historical fidelity, representation learning benefit, or H1/H2/H3.

## Results

The independent verifier reports `INTEGRATED_MECHANICS_AUDIT_PASS`, zero errors, 360 cells, 38,880 queries, full-capacity parity, and no checksum errors. All full-capacity strata achieved 1.0 query accuracy. Under bounded capacities, query accuracy was 1.0 for sparse, 0.998148 for duplicate/reconvergent, and 0.830556 for dense conditions (100 cells and 10,800 queries per stratum). Dense bounded cases recorded 1,680 overflow events; this is a descriptive association, not a causal proof. No latency, throughput, memory, or operation-cost comparison was made.

## Reproduction

From the repository root, with the frozen implementation commit checked out:

```sh
python experiments/shruti_cm5/integrated_bank_join.py --run results/shruti_integrated_bank_join_20261204_r1 271039c156823b4e4b27e1a5d0988a2ba51d35f4
python scripts/verify_shruti_integrated_bank_join.py --run results/shruti_integrated_bank_join_20261204_r1
```

The first invocation attempt used a mismatched commit argument and was rejected before execution; the failed attempt and corrected invocation are retained in `runner_attempts.jsonl`. The runner itself refused to create output until the exact frozen commit was supplied.

`SHA256SUMS` covers runner outputs; `ANALYSIS_SHA256SUMS` covers this report, verifier output, and attempt log. Environment and complete raw theories/events/queries are archived alongside them. See [the registered protocol](../../research/R3_SHRUTI_INTEGRATED_BANK_JOIN_PLAN.md) and [source audit](../../research/R3_SHRUTI_PRIMARY_SOURCE_AUDIT.md).
