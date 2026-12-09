# BoardgameQA oracle fixtures — draft 001

Status: **HAND-CALCULATED DESIGN ONLY; NOT CODED OR EXECUTED; NO BENCHMARK DATA USED.** These fixtures are authored from the proof rules and examples in Maher et al. (2020), not copied from BoardgameQA instances. They do not demonstrate that the benchmark's own solver implements the same formalism.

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
- Query `¬bird(t)`: `UNKNOWN`.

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

### F6 — ambiguity propagation via `λ`

- Facts: `{ a, b }`
- Rules: `r1: a => q`; `r2: b => ¬q`; `r3: q => u`; `r4: ¬q => ¬u`
- Preferences: none
- Query: `u`
- Expected: `UNKNOWN`. Both `q` and `¬q` are in the potential support closure `λ`, so each opposing rule body remains a live challenge. Neither `q` nor `¬q` is in the accepted `∂_{||}` closure, so neither rule for `u` can fire defeasibly. This fixture checks that support is not confused with proof and that uncertainty does not vanish at the next rule.

## Deliberate omissions / required expansion

This set covers only small ground theories and the six fixture categories above. It does not cover existential antecedents, the BoardgameQA sixth rule template, unbounded variable grounding, defeaters, longer superiority chains, strict conflicts, cyclic dependencies, multiple-body conjunction, or all three-way query conventions. Those omissions are explicit; no claim of full BoardgameQA coverage follows.

Before code is written, two independent reviewers should hand-derive each expected closure from the paper rules, and the proposed label map should be compared against BoardgameQA's documented generation convention. A future implementation should serialize for every fixture the `Δ`, `λ`, and `∂_{||}` closures, not just the final label, so disagreements can be localized. It should be checked against an independent implementation or source-grounded known answers before it is treated as an oracle.

## H / T / D / C / U

- **H:** A small, transparent ground `DL(∂_{||})` oracle can supply independently reviewable semantics for a narrowly scoped BoardgameQA pilot.
- **T:** Implement the three closures and compare all closure sets against two independently hand-reviewed fixture derivations; then run malformed-theory and termination probes.
- **D:** `PASS_MECHANICS_ONLY` requires exact closure agreement on every reviewed fixture and explicit rejection or handling of unsupported constructs. It would not validate benchmark labels or general semantics.
- **C:** The hand calculations may contain shared interpretive mistakes; a one-hop fixture suite is not sufficient for the benchmark's existential, conjunction, or long-depth cases; matching these examples cannot establish the generating solver's identity.
- **U:** Independent human review has not occurred, and the fixtures have not been executed. Current state: `DRAFT / NOT_RUN`.

## Sources

Maher et al. (2020), “Rethinking Defeasible Reasoning: A Scalable Approach,” *Theory and Practice of Logic Programming* 20(4), 552–586, [DOI](https://doi.org/10.1017/S1471068420000010), [arXiv HTML](https://arxiv.org/html/2001.00406). The Tweety pattern in F3 follows the paper's worked examples, adapted to ground constants. Other fixtures are newly authored diagnostics based on Section 4's definitions of definite/support/defeasible proof and team defeat.
