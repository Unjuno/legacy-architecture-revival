# R104 Amendment 001: template-overlap correction

**Registered:** 2026-12-08 UTC, before any R104 rows, model inputs, or scores were generated.  
**Scope:** one surface-template wording change and manifest version; all data split, task semantics, representations, hypotheses, metrics, gates, and resource limits in the frozen [R104 preregistration](R104_ROLE_AWARE_POOLING_H1_PREREGISTRATION.md) remain unchanged.

## Trigger

The fixed pre-generation audit rule requires zero normalized exact duplicates and no within- or cross-inventory token-set Jaccard ≥0.85. Attempt 001 found a single R104 v1 near duplicate at 0.8571428571: R104 `derived_from[15]` versus R63 `derived_from[0]`. There were no exact normalized duplicates; all other comparisons were below threshold. Attempt 001 is preserved unchanged at [archive](../results/r104_template_overlap_20261208_attempt001/README.md).

## Amendment and decision

Create `experiments/r104_role_aware_pooling/template_manifest_v2.json`, preserving all v1 templates except `derived_from[15]`, changed from “The archive traces artifact {a} to source {b}.” to “In the provenance map, {a} is the generated product and {b} its initiating record.” This changes no relation definition or split assignment; it reduces lexical overlap with R63. Do not overwrite or use v1 for data generation.

- **H:** Manifest v2 has no exact normalized duplicate and no token-set Jaccard ≥0.85 against R18, R19, R63, or itself.
- **T:** Rerun the same frozen static overlap auditor on all 96 R104 v2 templates and the same source manifests.
- **D:** Pass only when exact duplicate count is zero and no pair meets the 0.85 threshold. This is a lexical pre-generation gate, not a semantic-template review.
- **C:** Jaccard screening may miss semantic paraphrase overlap and may flag or miss harmless lexical patterns; the registered threshold is a mechanical safeguard only.
- **U:** No truth-condition, naturalness, generation, fit, dev, confirmation, H1, H2, H3, or historical-cause conclusion follows.

## Result

Attempt 002 passes. Across 96 templates, there are zero exact normalized duplicates; maximum token-set Jaccard is 0.4444 within R104, 0.4286 vs R18, 0.4000 vs R19, and 0.7778 vs R63; zero comparisons meet 0.85. The v2 manifest SHA-256 is recorded in the [attempt 002 archive](../results/r104_template_overlap_20261208_attempt002/README.md). R104 remains pre-data. This amendment authorizes no generation by itself: the generator, independent verifier, source freeze, and fit-only budget/data-integrity gates remain required.
