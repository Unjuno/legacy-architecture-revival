# R98 v2 blind semantic review guide, packet r2

**Review state: blank packet; no independent responses.** Packet r1 is superseded for blind review because its sidecar sheet included D-assertion summaries generated directly from the gold edge annotations. Packet r2 removes those hints and imposes a two-phase review.

## Phase 1: clause semantics, blind to sidecars and gold

Give the reviewer **only** `R98_V2_BLIND_REVIEW_WORKBOOK_R2.csv` and this guide's link definitions. Do not provide the sidecar or case-decision sheets, source contract, code, parser diagnostics, or expected mechanics results. Ask the reviewer to record identity/role/date separately and confirm whether they have seen the source gold; if yes, mark `NOT_BLIND`.

For each clause, enter every directed typed edge it entails using edge slots 1–3. Mark `NO_EDGE` only if the clause entails none; mark `AMBIGUOUS` if materially different readings remain; resolve all entity references or mark them unclear. The link meanings are:

- `I`: individual instance → type.
- `D`: subtype → supertype.
- `S`: frame type → role slot.
- `C`: role slot → admissible filler type.
- `F`: role slot → actual filler individual.
- `V`: source type → contextual alternate type.

Do not infer additional edges from a case theme or unstated background. Do not repair wording while reviewing. Once all 24 clause rows are completed, dated, and frozen, preserve a copy/hash before opening Phase 2.

## Phase 2: sidecar and case reasoning

Only after Phase 1 is frozen, give the reviewer `R98_V2_BLIND_SIDECAR_REVIEW_R2.csv` and `R98_V2_BLIND_CASE_DECISIONS_R2.csv`. Copy the reviewer's own D edges from Phase 1 into `reviewer_derived_D_assertions`; do not provide the gold D list. Assess each disjointness pair only for formal consistency with the reviewer-derived D lattice. The type names are arbitrary symbols; outside world knowledge cannot validate that a real-world pair is disjoint.

Then independently fill case status and candidate/selected views using only the reviewer's own Phase 1 edges plus the explicit disjointness pair:

- Constraint path: `I D* S`.
- View path: `I D* V D* C^-1`.
- A violation exists if the actual filler type is disjoint from any active C target.
- A view repairs the violation only if its target is a subtype of every active C target.
- If several views repair, accept the unique most-specific one under D; tied/incomparable maxima defer.
- If there is no violation, accept no view; if a violation has no repairing view, return `NO_REPAIR`.

## Frozen acceptance rule

After all reviewer fields are frozen, the author may unblind and compare. A fixture packet passes only if every clause is clear and the reviewer-derived complete edge set matches the frozen edge set exactly (including direction/multiplicity); every sidecar pair is consistent with the reviewer-derived D lattice; every case decision/view set matches the frozen mechanics expectation; and independent graph-oracle replay remains exact. Any disagreement, ambiguity, or unclear case is `REVIEW_FAIL_OR_UNCERTAIN`; preserve it and use an additive versioned correction plus a fresh blind review. Do not average, silently alter labels, tune a parser on responses, or change adequacy thresholds.

Even a pass validates only these five author-written fixtures. It does not establish baseline competence, a non-ceiling H1 design, natural-language coverage, or permission to create benchmark splits.

## Packet integrity

The no-overwrite r2 builder is `scripts/build_r98_blind_review_packet_r2.py`; the verifier is `scripts/verify_r98_blind_review_packet_r2.py`. It creates 24 clause rows, 3 sidecar rows, and 5 case rows with opaque case identifiers. The D field in the sidecar sheet is blank and is intended to be filled from the reviewer's own frozen Phase 1 annotations. The manifest explicitly records that no gold D assertions were seeded.
