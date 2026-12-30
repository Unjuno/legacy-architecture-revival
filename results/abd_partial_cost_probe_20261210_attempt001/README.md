# ABD-Partial cost probe attempt 001

**Outcome:** `PASS_SEMANTIC_COUNTEREXAMPLE; NOT_UPSTREAM_RUNTIME; NO BENCHMARK PAYLOAD`.

The preregistered exhaustive two-element Boolean world has three satisfying completions with alpha costs `[1, 1, 2]`. The exact best-case cost is 1, while another valid SAT witness has cost 2. Therefore the cost of an arbitrary satisfying model is not guaranteed to equal the stated best-case minimum. This confirms the semantic counterexample in the preregistered toy world.

This does **not** execute or patch the pinned ABD Z3 evaluator, establish that Z3 returns the cost-2 witness on any particular run, show that released instances use completion-dependent alpha costs, or determine whether the published tables/frozen cache are affected. It is not ABD benchmark evidence and no H1/H2/H3 result. No Z3 dependency was installed; Python standard-library Boolean enumeration only was used.

## Reproduction

From the project root:

```bash
python experiments/abd_partial_cost/probe.py
```

The script is deterministic and exhaustive (four assignments). Raw output is preserved in [`enumeration.json`](enumeration.json). The protocol is [preregistered here](../../../research/ABD_PARTIAL_COST_PROBE_PREREGISTRATION_20261210.md).
