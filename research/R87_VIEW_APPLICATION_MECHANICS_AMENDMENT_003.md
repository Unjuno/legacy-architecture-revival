# R87 View Application mechanics amendment 003

Date: 2026-12-10, after source recheck and attempt002. This amendment registers a new diagnostic. Attempt001 remains `FAIL_MECHANICS`; attempt002 remains a pass under its project-defined target-identity contract, not a source-conformance claim.

## Source-grounded clarification

The primary-source recheck of Norvig (1989) §9.3, pp. 609–610, finds that View Application applies a stored source-to-view mapping in a constraint/role context. The paper does not define graph-level equality for view IDs or all details of dominance. For this project diagnostic, candidate identity will be the application of one `V` triple `(source,target)` to one constraint slot. Repeated identical triples are normalized as one fact. Distinct source-target triples remain distinct mapping candidates even when they share a target. Specificity is evaluated on the declared alternate target type lattice; source types in the ambiguous control are deliberately incomparable, so neither mapping dominates the other. These are explicit operational assumptions for this diagnostic, not a full KODIAK reconstruction.

## H / T / D / C / U

- **H:** With graph facts treated as a set and view applications identified by `(V source, V target, constraint slot)`, the runtime agrees with an independently coded regex/type-lattice oracle on duplicate-fact idempotence, source-distinct equal-target deferral, target-specificity selection, tie deferral, reversed-V rejection, and no-violation suppression.
- **T:** Evaluate seven frozen data-free cases: (1) one `BadA V Shared` fact; (2) the same fact repeated; (3) an instance with two incomparable types `BadA` and `BadB`, both disjoint from active `Good`, with `BadA V Shared` and `BadB V Shared`, `Shared D Good`; (4) one source with `V` links to `General` and `Specific`, where `Specific D General D Good`; (5) one source with V links to two incomparable `A` and `B` targets, each a subtype of `Good`; (6) a reversed-V control; and (7) a no-violation control. Compute candidate paths with the direct regex-path oracle and decisions with an independently implemented edge-identity rule.
- **D:** `PASS_MAPPING_IDENTITY_MECHANICS` only if (a) cases 1–2 have identical canonical graph/hash, paths, and `ACCEPT` mapping decision; (b) case 3 retains two distinct mappings and returns `DEFER` with both mapping IDs; (c) case 4 selects only the more-specific target mapping; (d) case 5 returns `DEFER` with both candidates; (e) reversed-V has no path; and (f) the no-violation case returns `NO_VIOLATION`. Any mismatch is `FAIL_MECHANICS`; incomplete execution is `PARTIAL`.
- **C:** The paper does not define a canonical view identifier or the full dominance relation; the operational edge identity and target-lattice rule are hypotheses. Distinct mapping edges might be coalesced or ranked differently in KODIAK. The finite graphs may miss other interactions.
- **U:** Data-free project fixtures only. No natural language, external labels, human agreement, H1/H2/H3, efficiency, or historical-cause inference.

## Preservation

Keep attempt001 and attempt002 immutable, including their distinct scopes. Commit this amendment, the source recheck, and all code needed for attempt003 before executing it. Save exact inputs, candidate paths, mapping decisions, environment and checksums at a new result path. Do not use any generated corpus. Overall research objective remains ACTIVE / NOT COMPLETE.
