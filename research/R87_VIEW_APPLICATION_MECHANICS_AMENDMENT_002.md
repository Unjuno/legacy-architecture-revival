# R87 View Application mechanics extension amendment 002

Date: 2026-12-10, after preserving attempt001. This amendment registers a new diagnostic attempt; it does not revise attempt001's `FAIL_MECHANICS` outcome.

## Finding motivating the amendment

The original 384-case run found 16 decision mismatches in its `same_target_two_edges` bundle. Inspection showed that `build_case` ignores the view tuple's descriptive name and emits the identical graph triple `(Bad, V, Shared)` twice. The runtime counts matching `V` fact rows and drops a candidate unless exactly one row is present. Thus the registered bundle was a duplicate-fact multiplicity control, not two distinct graph edges as its label implied.

## Frozen graph and view identity contract

For this project-defined finite task, graph facts are a **set of directed labeled triples**. Repeating the exact same triple does not change graph meaning. A selected view is identified by its alternate target concept within a decision slot; multiple path witnesses or source types that reach the same target do not create competing view identities. Candidate path provenance is still retained and reported separately. These are explicit operational choices for the project prototype, not claims about Norvig's original KODIAK representation.

## H / T / D / C / U

- **H:** Under the frozen set-of-triples and target-concept view-identity contract, the runtime is invariant to duplicate exact fact rows and agrees with the independent path/type-lattice oracle when two distinct V source edges lead to the same selected target.
- **T:** Compare (1) one `(Bad,V,Shared)` fact with two repeated copies, and (2) a true violation with `filler I BadLeaf`, `BadLeaf D Bad`, and distinct facts `BadLeaf V Shared` and `Bad V Shared`; in both cases `Shared D Good`, and the active slot requires `Good`. Compute paths using the existing direct regex oracle; calculate target-level final decisions with its frozen finite-type rule. Also include reversed-V and no-violation negative controls. Do not add text, models, corpus rows, or H1/H2/H3 metrics.
- **D:** `PASS_IDEMPOTENT_VIEW_IDENTITY` only if the single-fact and repeated-fact forms have identical canonical graph hashes, path candidates, and final decision; both distinct-source path witnesses are retained; final decision is exactly one `ACCEPT [Shared]`; reversed-V does not yield a candidate; no-violation yields `NO_VIOLATION`. Any mismatch is `FAIL_MECHANICS`; incomplete output is `PARTIAL`.
- **C:** The set and target-identity rules are project-level design choices. A different intended representation might treat view mappings as source-target objects; if so, this contract must be reconsidered before language data are generated. Path enumeration and final agenda selection are separate claims.
- **U:** This test is data-free and small. It does not establish Norvig/KODIAK equivalence, language entailment, independent human review, H1/H2/H3, runtime efficiency, or historical cause.

## Execution and archive

Preserve attempt001. Commit this amendment and all code changes before executing attempt002. Save the exact canonical inputs, path sets, decisions, hashes, environment and command under a new immutable result directory. Report the existing 384-case `FAIL_MECHANICS` separately; an attempt002 diagnostic pass cannot retroactively turn attempt001 into a pass or validate the broader 384-case family. Overall objective remains ACTIVE / NOT COMPLETE.
