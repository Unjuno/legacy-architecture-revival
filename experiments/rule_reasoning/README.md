# Synthetic rule reasoning transfer

This directory contains the R3 RuleTaker-style synthetic mechanics scaffold. The initial representation-transfer proposal and its adequacy amendment are in [`research/R3_RULE_REASONING_REPRESENTATION_PLAN.md`](../../research/R3_RULE_REASONING_REPRESENTATION_PLAN.md).

The project-authored generator, typed representation schema, deterministic positive-Horn closure engine and a deterministic grammar parser are implemented. No RuleTaker/ProofWriter dataset payload or copied templates are used. Both closures match and parser A recovers gold structures on all 72 scaffold examples. Because A is at ceiling, these examples are excluded from confirmatory H1/H2 evaluation. They are mechanics checks, not model-performance results.

Run from repository root after implementation:

```bash
python scripts/verify_rule_reasoning.py
```

Results must go into a new dated directory; never overwrite prior runs.
