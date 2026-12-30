# FIRE candidate source audit r1

**Status: SOURCE/METADATA AUDIT ONLY.** No train, dev, or test split file was downloaded, parsed, or scored. One example appeared in the author repository README excerpt; the split content remains unopened. Record and exclude any exact matching item before a future R31 run.

## Audit result

FIRE is a conditional H2 candidate for financial relation extraction. The author paper and pinned repository declare CC BY 4.0; pinned split sizes and Git blob IDs are recorded in [`research/R31_FIRE_H2_CANDIDATE_AUDIT.md`](../../research/R31_FIRE_H2_CANDIDATE_AUDIT.md). It provides 2,117 train, 454 dev, and 454 public test sentences, 13 entity types, and 18 relations. The test is publicly distributed, so it must be protected as a one-time registered evaluation rather than described as blind.

The paper's published test results (not reproduced here) include relation micro-F1 of 67.41±0.92 for SpERT and 68.25±0.44 for REBEL. The paper also reports single-annotator limitations and modest inter-annotator relation agreement. A future gold-entity-pair student study would be scoped to relation classification; it cannot claim complete extraction efficiency without entity detection in the measured path.

## Provenance

- Paper DOI: `10.18653/v1/2024.findings-naacl.230`
- Repository commit: `5369a3bc47f99e836c1bf2a71e7ebd3bf3de1be7`
- Dataset license: CC BY 4.0
- License file SHA-256: `f5b745ef98087f531e719ee8ca6a96809444573ecc7173c6fa68eaad39b3cc3f`
- Split payloads: not accessed

## Decision

Proceed only to preregistered train-only schema/rights preflight. No R31 model experiment is frozen or run. Overall goal remains **ACTIVE**.
