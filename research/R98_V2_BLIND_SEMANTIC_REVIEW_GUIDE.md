# R98 v2 blind semantic review guide

**Review state: blank packet; not an approval.** This packet is prepared for an independent reviewer who did not author the R98 v2 clauses. The packet withholds intended edge arrays, mechanics expectations, and A-v1/A-v2 outputs. Complete the packet before inspecting the source contract or any parser result.

## Scope and task

Review the 24 English clauses in `R98_V2_BLIND_REVIEW_WORKBOOK.csv` and the three structured type-disjointness assertions in `R98_V2_BLIND_SIDECAR_REVIEW.csv`. The clause sheet uses opaque case identifiers. Use `R98_V2_BLIND_CASE_DECISIONS.csv` to record, for each case, the graph you independently derive and the resulting violation/view decision. Do not infer edges from a case name; names are opaque.

This is a review of a project-defined formal toy semantics inspired by Norvig (1989), not of an established natural-language annotation standard. Apply only these declared link meanings:

- `I`: an individual is an instance of a type.
- `D`: a subtype points to its supertype.
- `S`: a frame type points to one of its role slots.
- `C`: a role slot points to an admissible filler type.
- `F`: a role slot points to its actual filler individual.
- `V`: a source type points to its contextual alternate type.

For case-level reasoning, a constraint path is `I D* S`; a view path is `I D* V D* C^-1`. The structured disjointness sheet is common background knowledge, not a sentence-derived edge. A violation exists if the actual filler type is disjoint from any active C target. A view repairs a violation only if its target is a subtype of every active C target. If several views repair, select the uniquely most-specific one under D; ties or incomparable maxima defer. No violation means no view is accepted in this task.

The type names are abstract symbols. Assess whether each disjointness pair is internally consistent with the displayed subtype assertions; do not use outside world knowledge to decide whether two real-world categories are disjoint. This review cannot establish empirical semantic truth of arbitrary sidecar facts.

## Blindness and independence

Before beginning, record reviewer identity/role/date in the packet files or a separate signed note. Confirm that you did not inspect `r98_semantic_contract_v2.json`, the baseline code, parser diagnostics, or expected decisions. If you have already seen them, mark the review **NOT_BLIND** and do not count it as independent confirmation.

For each clause, enter the complete set of directed typed edges you believe the sentence entails. Use one row per clause and fill edge slots 1–3; mark `NO_EDGE` only if none is entailed. Mark a clause `AMBIGUOUS` if more than one materially different graph reading remains. Record an explicit rationale for any non-clear reading. Do not repair the wording while reviewing.

For each sidecar row, record `CONSISTENT`, `CONTRADICTED_BY_D`, or `UNCLEAR`, and list any missing or conflicting type facts. For each case, independently derive whether a type violation exists, which alternate views repair it, and the final outcome (`ACCEPT`, `NO_REPAIR`, `NO_VIOLATION`, `DEFER`, or `UNCLEAR`). Base this on your own clause-edge annotations and the sidecar, not an assumed graph.

## Frozen acceptance rule for this fixture review

The packet is eligible for a separate author adjudication only if:

1. Every clause is marked `CLEAR`, with all entity references resolved.
2. After unblinding, the reviewer-derived edge set equals the frozen declared edge set exactly for every clause, including direction and multiplicity.
3. Every sidecar pair is judged `CONSISTENT`, with no missing/conflicting D fact.
4. Every independently derived case outcome and selected view set matches the frozen mechanics expectation, and the independent graph-oracle replay remains exact.

Any mismatch, ambiguity, or `UNCLEAR` decision yields `REVIEW_FAIL_OR_UNCERTAIN`; preserve the packet and responses, then make a versioned correction and request a fresh blind review. Do not average disagreements away, silently edit the gold, tune a parser from these answers, or alter the R98 H1 ceiling/adequacy thresholds after review.

Even a complete pass validates only these five author-authored fixtures. It does not establish a competent symbolic baseline, a non-ceiling H1 task, general language validity, or authorization to generate benchmark splits. Those require separate preregistered gates.

## Reproduction and packet integrity

The no-overwrite packet builder is `scripts/build_r98_blind_review_packet.py`. It reads the frozen v2 draft, writes 24 clause rows, 3 sidecar rows, and 5 opaque case-decision rows, and refuses to overwrite any packet or responses. `R98_V2_BLIND_REVIEW_PACKET_MANIFEST.json` records the contract hash and confirms that edge arrays, intended checks, mechanics expectations, and parser outputs are excluded from the reviewer packet.
