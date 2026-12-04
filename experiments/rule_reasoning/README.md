# Synthetic rule reasoning transfer

This directory is reserved for the R3 RuleTaker-style synthetic representation-transfer screen. The scope and pre-registered hypotheses are in [`research/R3_RULE_REASONING_REPRESENTATION_PLAN.md`](../../research/R3_RULE_REASONING_REPRESENTATION_PLAN.md).

The first implementation milestone is the project-authored generator, typed representation schema, and deterministic positive-Horn closure engine. No RuleTaker/ProofWriter dataset payload or copied templates are used. The fixed engine must be verified against an independent reference enumerator before any teacher or student training. Synthetic generator checks are mechanics checks, not model-performance results.

Run from repository root after implementation:

```bash
python scripts/verify_rule_reasoning.py
```

Results must go into a new dated directory; never overwrite prior runs.
