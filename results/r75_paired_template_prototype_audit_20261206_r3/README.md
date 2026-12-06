# R75 paired wording probes — role audit r3

Status: **ROLE-CONTRACT DIAGNOSTIC PASS; SEMANTIC REVIEW INCOMPLETE**. This data-free audit follows the correction of a substantive C/F argument-role error. The machine metadata now distinguish C `(relation_slot, filler_type)` from F `(relation_slot, actual_filler)` and I `(individual, class)` from D `(subclass, superclass)`. The verifier reports all eight pairs consistent with that declared role contract.

The revised scan finds zero exact old R1 cue-string hits. Pairwise word-set Jaccard is 0.08–0.15 for C/F and 0.23–0.57 for I/D. C/F overlap is expected to be lower because the target arguments have different semantic types; the score is not an embedding or semantic metric. The role-contract check verifies the registry metadata, not that ordinary readers entail the intended edges.

The earlier prototype versions and r1/r2 archives are preserved. Current exact wording, project-author decisions and remaining concerns are in [prototype semantic review](../../research/R75_PROTOTYPE_SEMANTIC_REVIEW.md). No independent language review, accepted template registry, or corpus data exist. Do not generate examples from these probes.

Reproduce:

```bash
python scripts/audit_faustus_r75_paired_prototypes.py
```
