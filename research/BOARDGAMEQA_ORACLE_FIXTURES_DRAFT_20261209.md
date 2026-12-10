# BoardgameQA oracle fixtures — draft 001

Status: **PROJECT FINITE-GROUND PROTOTYPE CODED; DIRECT AND c1–c8/CLINGO AUTHORED-FIXTURE CHECKS PASS; BOARDGAMEQA SOLVER MAPPING UNRESOLVED; NO BENCHMARK DATA USED.** F1–F7 matched pinned Silkie; original F8 did not. A temporary, isolated Silkie index change matches F8, and the formal c1–c8 route matches F1–F10 on selected hierarchical fixtures. Neither establishes that BoardgameQA's generator implements Maher et al. (2020) `DL(∂_{||})` exactly.

## Scope and label mapping

The target is the propositional/ground subset of `DL(∂_{||})` from Maher et al. (2020), Sections 2 and 4, DOI [10.1017/S1471068420000010](https://doi.org/10.1017/S1471068420000010). For each theory, compute definite closure `Δ`, support closure `λ`, then defeasible proof closure `∂_{||}`. `λ` means potential support, not an accepted conclusion. A query literal is mapped as follows for this fixture design:

- `PROVED`: `+∂_{||} q` is derivable.
- `DISPROVED`: `+∂_{||} ¬q` is derivable and `+∂_{||} q` is not.
- `UNKNOWN`: neither `+∂_{||} q` nor `+∂_{||} ¬q` is derivable.

The paper assumes defeasible consistency. If both sides are derivable, mark the fixture `INVALID_THEORY_OR_ORACLE_ERROR`, not a fourth benchmark answer. This mapping is a proposed oracle convention that must be checked against BoardgameQA's generator before adoption.

All rules below are ground unless stated otherwise. `a -> b` is a strict rule; `a => b` is defeasible. `r > s` means rule `r` is superior to `s`. Only these operators are used in the draft fixtures.

## Hand-calculated fixtures

### F1 — fact entailment

- Facts: `{ bird(t) }`
- Rules/preferences: none
- Query: `bird(t)`
- Expected: `PROVED` (`+Δ`, therefore `+λ` and `+∂_{||}`).
- Query `¬bird(t)`: `DISPROVED`, because `bird(t)` is definitely provable.

### F2 — ordinary defeasible inference

- Facts: `{ bird(t) }`
- Rules: `r1: bird(t) => flies(t)`
- Preferences: none
- Query: `flies(t)`
- Expected: `PROVED`; the body is `+∂_{||}` and there is no definitely established complement or undefeated opposing rule.

### F3 — prioritized exception (source's Tweety pattern)

- Facts: `{ penguin(t) }`
- Rules: `r1: bird(t) => flies(t)`; `r2: penguin(t) => ¬flies(t)`; `r3: penguin(t) -> bird(t)`
- Preference: `r2 > r1`
- Query: `flies(t)`
- Expected: `DISPROVED`; `¬flies(t)` is `+∂_{||}` because its applicable rule defeats the opposing `r1`.

### F4 — unresolved symmetric conflict

- Facts: `{ a, b }`
- Rules: `r1: a => q`; `r2: b => ¬q`
- Preferences: none
- Query: `q`
- Expected: `UNKNOWN`; both sides are potentially supported in `λ`, but neither side defeats the opposing applicable rule in `∂_{||}`.

### F5 — team defeat (not individual defeat)

- Facts: `{ a, b, c, d }`
- Rules: `r1: a => q`; `r2: b => q`; `s1: c => ¬q`; `s2: d => ¬q`
- Preferences: `r1 > s1`; `r2 > s2`
- Query: `q`
- Expected: `PROVED` under team defeat: each opposing rule is defeated by some applicable rule for `q`, although neither `r1` nor `r2` individually outranks both opponents. Query `¬q`: not derivable. A checker that requires one rule to defeat all opposing rules is implementing individual defeat and must fail this fixture.

### F6 — ambiguity propagation versus blocking

- Facts: `{ quaker(nixon), republican(nixon) }`
- Rules: `r1: quaker(nixon) => pacifist(nixon)`; `r2: republican(nixon) => ¬pacifist(nixon)`; `r3: pacifist(nixon) => ¬continues_war(nixon)`; `r4: republican(nixon) => continues_war(nixon)`
- Preferences: none
- Query: `continues_war(nixon)`
- Expected under an ambiguity-propagating, team-defeat variant: `UNKNOWN`; support for both pacifist polarities keeps the opposing rule live, while neither side is defeasibly proved.
- Expected under an ambiguity-blocking, team-defeat variant: `PROVED`; the ambiguous pacifist conclusion does not propagate through `r3`, leaving `r4` to prove that Nixon continues a war.
- Provenance: newly authored from the Silkie documentation's Nixon/Quaker/Republican contrast, with `r3` rendered defeasibly to make the stated ambiguity distinction testable. This checks a classic variant distinction, not exact equivalence to Maher `DL(∂_{||})`.

### F7 — finite-domain existential antecedent

- Domain: `{x1, x2}`
- Facts: `{ p(x2,a) }`
- Source-form rule: `r: (∃X p(X,a)) => q`
- Proposed ground expansion: `r_x1: p(x1,a) => q`; `r_x2: p(x2,a) => q`
- Query: `q`
- Expected under the proposed finite-domain reading: `PROVED`, because `x2` witnesses the antecedent and its grounded rule instance applies. With no `p(x,a)` fact for either domain element, `q` is `UNKNOWN`.
- Status: the BoardgameQA paper's rule template is existential in the body, while Maher et al.'s rule language uses range-restricted variables in rule bodies. The ground expansion is a plausible bridge, not yet an established equivalence for the benchmark's solver or all preference interactions. Review against its exact generator is required.

### F8 — defeater blocks without proving

- Facts: `{ a(x), b(x) }`
- Rules: `r1: a(x) => q(x)`; `d1: b(x) ~> ¬q(x)`
- Preferences: none
- Queries: `q(x)`, `¬q(x)`
- Expected: `UNKNOWN` for both. The defeater `d1` is an opposing rule that can prevent `r1` from proving `q`, but a defeater is not in `R_sd` and therefore cannot itself prove `¬q`.
- Purpose: check the distinction between being an opponent in `R[~q]` and being a candidate supporter in `R_sd[q]`.

## Deliberate omissions / required expansion

This set covers only small ground theories and the eight fixture categories above. F1–F7 outputs matched a pinned related-implementation cross-check, but F8's defeater behavior diverged: Silkie returned `q` PROVED and `¬q` DISPROVED where the fixture expects both UNKNOWN. Exact formal correspondence remains unverified. F7 proposes a finite-domain grounding for one existential antecedent but does not validate that transformation for the benchmark. The suite does not cover longer superiority chains, strict conflicts, cyclic dependencies, full conjunction behavior, multiple variable-binding patterns, or all three-way query conventions. Those omissions are explicit; no claim of full BoardgameQA coverage follows.

The label map has now been compared with BoardgameQA §§3–4, and an independent related-logic implementation outcome check has been archived. Before a project oracle is treated as valid, reviewers should still hand-derive each expected closure from the paper rules. A future implementation should serialize for every fixture the `Δ`, `λ`, and `∂_{||}` closures, not just the final label, so disagreements can be localized, and it should be compared with source-grounded known answers. The current Silkie check does not supply the same closure-level semantics.

## H / T / D / C / U

- **H:** A small, transparent ground `DL(∂_{||})` oracle can supply independently reviewable semantics for a narrowly scoped BoardgameQA pilot.
- **T:** Compare the implemented three closures against hand-reviewed expectations; verify F7's finite grounding against the paper/source solver; then add malformed-theory and termination probes.
- **D:** `PASS_MECHANICS_ONLY` requires exact closure agreement on every reviewed fixture and explicit rejection or handling of unsupported constructs. It would not validate benchmark labels or general semantics.
- **C:** The hand calculations may contain shared interpretive mistakes; a one-hop fixture suite is not sufficient for the benchmark's existential, conjunction, or long-depth cases; matching these examples cannot establish the generating solver's identity.
- **U:** Independent human review has not occurred, and the fixtures have not been executed. Current state: `DRAFT / NOT_RUN`.

## Sources

Maher et al. (2020), “Rethinking Defeasible Reasoning: A Scalable Approach,” *Theory and Practice of Logic Programming* 20(4), 552–586, [DOI](https://doi.org/10.1017/S1471068420000010), [arXiv HTML](https://arxiv.org/html/2001.00406). The Tweety pattern in F3 follows the paper's worked examples, adapted to ground constants. Other fixtures are newly authored diagnostics based on Section 4's definitions of definite/support/defeasible proof and team defeat.
