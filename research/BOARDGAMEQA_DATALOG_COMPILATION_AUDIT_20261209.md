# BoardgameQA `DL(∂||)` Datalog compilation source audit — 2026-12-09

Status: **PRIMARY-FORMAL-SOURCE CROSS-READ; NO EXECUTABLE DATALOG ENGINE RUN; NO BENCHMARK DATA.** This provides an independent formal description of the logic family, not evidence that BoardgameQA's solver uses it exactly.

## H / T / D / C / U

- **H:** A second paper by Maher gives a metaprogram/compilation whose rule treatment can independently check the ground prototype's defeater fixture and inform a conformance implementation.
- **T:** Read the primary metaprogram clauses and formal correctness results in Section 5–7, focusing on defeaters and `DL(∂||)` versus individual-defeat `DL(∂*||)`.
- **D:** The source check is useful if it states unambiguously where defeaters enter the overrule/defeat conditions and establishes the compilation's relation to the proof theory.
- **C:** The paper's author is also a coauthor of the foundational logic; this is an independent formal presentation but not an independent implementation. It does not verify our code or the BoardgameQA solver mapping.
- **U:** No code artifact was located in the paper's inspected content; no installed engine implements well-founded Datalog-negation in this environment. Runtime, conformance execution, and benchmark mapping remain open.

## Primary source

Michael J. Maher, “Defeasible Reasoning via Datalog¬,” *Theory and Practice of Logic Programming* 23(5), 986–1028 (2023 issue; published online 2021), DOI [10.1017/S1471068421000387](https://doi.org/10.1017/S1471068421000387), [arXiv:2106.10946](https://arxiv.org/abs/2106.10946).

Relevant passages in arXiv v1:

- **§5, pp. 12–13, clauses c1–c8:** the metaprogram encodes facts, strict rules, defeasible rules, defeaters, and superiority. For `DL(∂||)`, c7 defines `overruled(X)` from an applicable rule for the opposite literal using λ-body support; c8 defines `defeated(S, ~X)` only from a superior (`sup(T,S)`) strict or defeasible rule concluding X whose body is defeasibly provable. The text says c5–c8 correspond to the `+∂||` condition, including its universal opposition test.
- **§5, p. 13:** `DL(∂*||)` (individual defeat) replaces c6–c8 with c9–c11. This is distinct from the team-defeat calculus used in this project.
- **§7, Theorem 19, pp. 28–30:** proves equivalence between `+∂||` derivability and the Datalog-negation metaprogram's `defeasibly(q)` under well-founded semantics. The paper's compilation and correctness are formal results, not measured runtime results.
- **§8–9, pp. 31–35:** discusses structural properties and candidate Datalog execution strategies; it also notes the limited availability of complete well-founded-semantics engines and distinguishes exact execution from sound approximations.

For F8, a defeater headed `¬q` contributes an applicable opposite rule in c7 and can make q overruled. It is not eligible in c8's defeating-rule body, so it cannot itself prove `¬q` or defeat the opposing rule. With no superiority edge, the expected positive closures exclude both q and ¬q, yielding UNKNOWN/UNKNOWN. This agrees with the project prototype's F8 expected result and with the one-line temporary Silkie index diagnostic. These are two implementation observations checked against the same primary formal calculus, not two independent proofs.

## Implications

1. F8's hand expectation is supported by an explicit formal compilation, not solely by informal intuition. The unchanged pinned Silkie output is inconsistent with that reading on this fixture, and the temporary index mutation is a plausible narrow explanation.
2. The fixture suite still needs an independent review. The direct prototype and the Datalog metaprogram should be implemented/evaluated as separate routes before the project labels any oracle result semantically validated.
3. BoardgameQA's paper describes its solver as “based on” Maher et al. (2020). This 2021/2023 compilation paper concerns the same `DL(∂||)` proof theory but does not prove the benchmark used this metaprogram or its exact label adapter.
4. No performance claim follows from the paper's asymptotic size result. A local executor comparison would need to include grounding, compilation, query strategy, full-path runtime and memory, and an appropriate modern lightweight baseline.

## Reproduction / environment

This is a source audit, not a computational run. The paper was queried via alphaXiv and bibliographic metadata cross-checked against arXiv/Crossref. The local environment has no `clingo`, `xsb`, or `souffle` executable and no installed `clingo` or `pyDatalog` Python package; no dependencies were installed. Continue by locating an authorized exact well-founded-Datalog runtime or documenting a second evaluator derived from c1–c8, then independently review its clauses against the paper before any benchmark payload access.

Overall research goal: **ACTIVE / NOT COMPLETE**.
