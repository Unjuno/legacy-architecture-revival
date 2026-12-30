# R107 exact-commit source review packet

Date: 2026-12-08  
Review target: `Unjuno/legacy-architecture-revival`, branch `codex/legacy-architecture-revival-r1`, commit `a85561dd4d365a4a7f2231f903608f053766a705`.  
Status: **prepared; no independent reviewer response or attestation exists; R107 is not preregistered.**

This packet freezes the source surface for a read-only design/code review. It does not authorize data generation and does not claim that review has occurred. A later packet must bind any review decision to a new exact commit if relevant source changes.

## Requested review scope

Please inspect the exact target commit and report findings with file/line references. In particular:

1. **Source interpretation:** Does `research/R107_PRIMARY_SOURCE_AUDIT_001.md` accurately distinguish Norvig (1989) Table 2 path patterns and Table 3 collision suggestions from agenda/world-model acceptance? Are any claims broader than the primary source supports?
2. **Task construct:** Is the proposed task correctly described as supplied-structure candidate collision detection, rather than full FAUSTUS semantic understanding or accepted-inference prediction?
3. **Generator and deterministic streams:** Inspect the witness/path schedule, source-major noise indexing, forward/inverse edge construction, node permutation, canonicalization, and density/ID mapping. Identify ambiguity, bias, accidental target leakage, or seed coupling.
4. **Independent audit:** Assess whether the auditor is sufficiently independent of the generator for record validation, duplicate/isomorphism detection, query transport, and candidate-label reconstruction. Note shared specifications and where they prevent an independent semantic-gold claim.
5. **Split and identity integrity:** Assess split disjointness, graph identity, duplicate checks, the prototype-namespace incident, quarantine scope, and whether the fail-closed generation gate works as described.
6. **Candidate labels and evaluation:** Assess positive/negative query construction, class support, label-distribution reporting, sampling/weighting, leakage controls, and whether candidate proposals are interpreted correctly.
7. **Resource and comparison design:** Assess whether planned end-to-end and offline costs cover generation, duplicate checking, representation construction, inference, decoding/scoring, and storage, and whether comparisons can test H1/H2/H3 separately.
8. **Decision:** List blockers that must be resolved before a clean preregistration and fresh registered seed schedule. Separate correctness issues from scope/interpretation issues and optional improvements.

No production seed schedule is active. Please do not generate or inspect new seed-derived data as part of this source review.

## Current state and limits

- `REGISTERED_GENERATION_ENABLED` is false; `generate_record()` fails closed.
- There is no official fit, development, or confirmation corpus and no model trained on R107 labels.
- No R107 H1, H2, or H3 result exists. Mechanics fixtures are implementation checks only.
- Prior prototype identities/streams `107xxx`, `307xxx`, `900000+`, and exact fixture identity `fit/0/0` are quarantined and cannot be reused as registered data.
- The historical-cause claim (that prior failure came from weak representation rather than computation) is untested. The current proposed task could at most study a narrow candidate-collision subproblem.
- A review can resolve design/code concerns, but a subsequent clean preregistration must still choose fresh disjoint namespaces, freeze thresholds and analysis, and only then create registered fit/development data. Confirmation must remain sealed until the frozen decision rule is applied.

## Frozen source inventory

SHA-256 values below are for the exact target commit above. Any mismatch means the reviewer is not looking at the frozen source surface.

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
| `research/R107_CANDIDATE_LABEL_DISTRIBUTION_PLAN_20261208.md` | `ba77c431214299f6d6a3f0cc5ff82ce8151337d3fc962456d7ac0ede553c8735` |
| `research/R107_DESIGN_DRAFT_AMENDMENT_013.md` | `8312b36a3cef244f22960300671be54281a65c99329556580a5e6e10fed52cca` |
| `research/R107_PRIMARY_SOURCE_AUDIT_001.md` | `58d49f6f8840e4f9ec972879b2cdbb8b62705e9ba3353ffa93832a4c960f6fc8` |
| `research/R107_RESERVED_SEED_REUSE_QUARANTINE_20261208.md` | `5695ba7d5de2c91ec6c96698d3e84141b981bb2986d0a7aebd0729edd30bd498` |

The whole repository commit is also identified by the full Git commit hash in the header. The inventory is intentionally scoped to the R107 implementation, its mechanics checks, and the documents governing the source, label, and provenance claims; reviewers may report relevant dependencies elsewhere in the repository.

## Response format

Please return:

- reviewer name/affiliation or an explicit anonymous designation, and date;
- exact commit reviewed and whether all listed hashes matched;
- findings, each with severity, file/line, rationale, and concrete resolution;
- a conclusion of `BLOCKED`, `REVISE`, or `CLEAR_FOR_PREREGISTRATION_REVIEW` (the last does **not** authorize data generation by itself);
- any conflicts of interest or prior involvement with this design.

No response has been received at the time this packet was prepared. Do not describe the packet itself as independent review.
