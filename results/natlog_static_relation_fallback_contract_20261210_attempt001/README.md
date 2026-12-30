# Static relation fallback contract attempt001

Status: **PASS_MECHANICS_ONLY**. Eleven frozen authored evidence cases passed; one fabricated label was rejected. This verifies only typed adapter behavior for unique relations, polarity reversal, no-relation, OOV, conflicting multi-sense evidence, and nonmonotone rejection.

No WordNet query, benchmark data, model, parser, sentence answer, or timing comparison was used. Evidence arrays are hand-authored and do not validate WordNet's pointer interpretation, real word-sense distributions, contextual coverage, NatLog fidelity, H1/H2/H3, or efficiency. The conservative conflict rule may abstain often; prevalence is unknown.

Reproduce from repository root:

```bash
python experiments/natlog_h1/audit_static_relation_fallback_contract.py
```

The preregistration is [the contract](../../research/NATLOG_STATIC_RELATION_FALLBACK_CONTRACT_20261210.md). Raw output, environment and source snapshot are archived alongside this report. Overall objective **ACTIVE / NOT COMPLETE**.
