# R87 View Application mechanics amendment 004: current-contract regression

Date: 2026-12-10. Status: preregistered before the confirmatory replay.

## Scope and separation

This is a finite, data-free implementation regression for the output contract introduced by amendment003. It does not test natural-language interpretation, Norvig/KODIAK equivalence, any representation-learning hypothesis, or runtime efficiency. The earlier exploratory smoke run of the v2 verifier passed 15 cases before this amendment was written; it is not treated as confirmation. The confirmatory replay below must use the frozen runner and this protocol without code or threshold changes.

## H / T / D / C / U

**H — falsifiable hypothesis.** For all 15 previously archived typed-graph fixtures, the source-target-slot R87 executor returns the same complete candidate-path set and final decision as direct Table-2 regex enumeration plus the amendment003 finite type-lattice decision oracle. Its output candidate identifiers preserve `V-source -> V-target @ slot` identity. Repeating an identical fact does not alter the decision.

**T — minimum test.** Run `python scripts/verify_r87_view_application_mechanics_v2.py` once from the repository root at the exact committed source revision. The runner evaluates the 15 named fixtures retained from the earlier verifier: no-violation, repair/no-repair, competing candidates, type specificity and ties, D-path depths and cycles, reversed V direction, inherited disjointness, metadata isolation, and missing-structure indeterminacy. It also executes two diagnostics: legacy DFA provenance-loss visibility and rejection of a deliberately corrupted claimed label. It archives all per-case outputs, environment, and source commit.

**D — decision rule.** `PASS_CURRENT_CONTRACT` requires exact path-pair and decision equality for all 15 cases and successful completion of both integrity diagnostics. Any mismatch or exception is `FAIL_CURRENT_CONTRACT`; an inability to run or a changed implementation/fixture set is `NOT_RUN` pending a new amendment. No averaging or tolerance applies to these deterministic finite cases.

**C — competing explanations.** Agreement can arise because implementation and oracle share fixture construction, fact conventions, and some independent helper definitions. A finite authored graph suite can miss unmodeled graph shapes. The oracle formalizes project choices that Norvig leaves underspecified, particularly candidate identity and dominance. Passing therefore does not prove historical fidelity or semantic adequacy.

**U — uncertainty.** No sampling uncertainty is estimated: these are deterministic mechanics checks, not sampled observations. Scope uncertainty remains high beyond the 15 fixtures and the explicit amendment003 contract. No human semantic attestation, data-derived graph, or performance measurement is included.

## Freeze and provenance

The prior smoke pass exposed no failing case, but was exploratory and is reported only as implementation development. This protocol is committed before the archived confirmatory replay. The replay must create a new immutable `results/r87_view_mapping_identity_20261210_attempt004/` directory and record the committed runner and oracle-source hashes. The earlier attempt001 failure, attempt002 target-only pass, attempt003 focused source-target diagnostic, and old verifier's output-schema incompatibility remain unchanged.
