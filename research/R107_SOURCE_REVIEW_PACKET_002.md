# R107 exact-commit source review packet 002

Date: 2026-12-08  
Review target: `Unjuno/legacy-architecture-revival`, branch `codex/legacy-architecture-revival-r1`, commit `ddf5753c85b48045c30943c854eafcb80cb9bd5a`.  
Status: **prepared; no independent reviewer response or attestation exists; R107 is not preregistered.**

This packet supersedes packet 001 as the current review target because it includes the later density-scope amendment and exhaustive tiny-graph parity runner. It does not authorize data generation. Any source mismatch requires review against the exact code hashes below, not a moving branch.

## Review scope

Please review the exact source inventory and report findings with file/line references:

1. Norvig (1989) Table 2/Table 3 transcription and the boundary between a collision suggestion and an accepted inference.
2. Whether the proposed task is accurately limited to supplied-structure candidate-collision detection, not full FAUSTUS semantic understanding.
3. Generator witness schedule, deterministic stream indexing, noise fact selection, inverse-edge representation, node permutation, and graph identity.
4. Auditor/oracle algorithmic separation and the limits of their shared Table-2/Table-3 specification. Assess what the tiny-graph parity domains do and do not establish.
5. Split identity/disjointness and duplicate-isomorphism checks, including the `107xxx`, `307xxx`, `900000+`, and `fit/0/0` quarantine and fail-closed generation gate.
6. Candidate-label meaning, class-support assumptions, fit sampling/weights, distribution audit, and confirmation leakage controls.
7. Density-mixture estimand, mandatory sparse/dense reporting, and the claim restriction in Amendment 014.
8. Full-route/offline resource coverage and the separation of H1/H2/H3 claims.
9. Concrete blockers to clean preregistration, with correctness issues separated from interpretation limits and optional improvements.

This review is read-only. Do not generate or inspect new seed-derived data. A conclusion of `CLEAR_FOR_PREREGISTRATION_REVIEW` would clear only the design/code review; a subsequent protocol freeze and fresh production seed allocation would still be needed before generation.

## Current status

- `REGISTERED_GENERATION_ENABLED` is false and `generate_record()` fails closed.
- No official R107 fit, development, or confirmation corpus exists; no R107 model has been trained on registered labels.
- No R107 H1, H2, or H3 result exists. Mechanics and bounded parity reports are not performance evidence.
- Prototype namespaces/identity `107xxx`, `307xxx`, `900000+`, and exact fixture ID `fit/0/0` remain quarantined.
- The exact tiny-graph parity report checks 128,981 graph-role cases / 191,250 candidate vectors but both implementations intentionally share the same source-derived semantics.
- Amendment 014 limits any pooled claim to the fixed 50/50 density mixture and requires stratum reports; actual label balance and stratum performance remain unknown.
- Historical-cause claims remain untested.

## Frozen source inventory

SHA-256 values bind each listed file at review target commit `ddf5753c85b48045c30943c854eafcb80cb9bd5a`. Verify all values before review.

| Path | SHA-256 |
|---|---|
| `experiments/faustus_r107/__init__.py` | `ac189abd9e710a041107443f796f6e9f914e70a74e537ca1a3e9dd10689a6917` |
| `experiments/faustus_r107/auditor.py` | `a87efec9cc7f1e125eba2db74139cbb970e12ea60c1dbcf974bd097916640489` |
| `experiments/faustus_r107/contracts.py` | `3600fba05146fcbd62d4bc6a34806fe74b4b9d84ceef6ad812428374a08b74fe` |
| `experiments/faustus_r107/generator.py` | `675955ccfad2a883f72d201f4117ddf09b2cf7df79e12c2d8ac4bdd15a1db6b9` |
| `experiments/faustus_r107/label_distribution.py` | `9be3ddee5d42816cd42f18896206190afdf4eeaf97c99b87be732734f1adcd8c` |
| `scripts/check_r107_contract_fixtures.py` | `1f2c1f2e3bc5dc2213b529d30152f952c4bacd601fe463058133807ede2baeea` |
| `scripts/check_r107_density_composition.py` | `1dc29b3d68d5d279da024fa1599028eb3ce4fd374e416c92e23169b69a94bfc5` |
| `scripts/check_r107_density_id_allocation.py` | `889a5612e05c3b029ceca68c37bc7aee3e2708803a7be3ba002fafb51bacfbe2` |
| `scripts/check_r107_density_property_composition.py` | `698de1a6e3473caf6e3f7dadfb368a376dac07ef2a60e488cefdbc2bcd167ca6` |
| `scripts/check_r107_density_relation_direction.py` | `9f49692c6c5ef0e6ced8255b2df8981c657d734f1fed4f6333ea7acbdf538eb7` |
| `scripts/check_r107_generator_mechanics.py` | `3140a9a0b067771e8abd41f6d5b3fb718c9d78ab43ab1ae6a30941bde92f0eca` |
| `scripts/check_r107_independent_auditor.py` | `887f75f0467767d19bf1e5db609852124fa495c5acef13f8a74bff107e6f6609` |
| `scripts/check_r107_label_distribution_mechanics.py` | `f717d62ca3343b5f30c6466a02ec800dfada26421824558c6dce3c4aaf7de685` |
| `scripts/check_r107_small_graph_oracle_parity.py` | `1b1a58e707db6e9d12138b6a710d6bb12f70eef836b999b56dc0c42999427276` |
| `scripts/report_r107_density_noise_arithmetic.py` | `acb0405d5e3afffa0ad7df14230b157110e815fea336ddc09f84e003ef11a53e` |
| `research/R107_CANDIDATE_LABEL_DISTRIBUTION_PLAN_20261208.md` | `ba77c431214299f6d6a3f0cc5ff82ce8151337d3fc962456d7ac0ede553c8735` |
| `research/R107_DESIGN_DRAFT_AMENDMENT_013.md` | `8312b36a3cef244f22960300671be54281a65c99329556580a5e6e10fed52cca` |
| `research/R107_DESIGN_DRAFT_AMENDMENT_014.md` | `dabc94fc0fee16dafef1ac8b958354a86412f6d93ac38e5188f4ec9df858a8e1` |
| `research/R107_DESIGN_DRAFT_AMENDMENT_015.md` | `f7c8c0adc686905638e89458d22fe6101dee0f0cb5fde908dac7eef6b8f07104` |
| `research/R107_PRIMARY_SOURCE_AUDIT_001.md` | `58d49f6f8840e4f9ec972879b2cdbb8b62705e9ba3353ffa93832a4c960f6fc8` |
| `research/R107_RESERVED_SEED_REUSE_QUARANTINE_20261208.md` | `5695ba7d5de2c91ec6c96698d3e84141b981bb2986d0a7aebd0729edd30bd498` |
| `research/R107_FAUSTUS_COLLISION_GNN_H3_DESIGN_DRAFT.md` | `30cbdae5653c85572fb4c008fa66ffb12750239e061c25d07c76e569a68cc84c` |
| `research/R107_FORMAT_RESOURCE_PREFLIGHT_DRAFT_001.md` | `0f36a0977a54b7fcaf6feee5eeaebad6f0003f4c3ba3e800c2bf6bc1e411cd4e` |

The listed per-file hashes are the frozen identity of the material under review.

## Reviewer response format

Return reviewer identity or explicit anonymity, date, exact commit, hash-match result, conflicts/prior involvement, and findings with severity, file/line, rationale, and proposed resolution. Conclude `BLOCKED`, `REVISE`, or `CLEAR_FOR_PREREGISTRATION_REVIEW`. No reviewer response has been received.
