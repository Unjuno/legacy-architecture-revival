# BoardgameQA `DL(∂||)` Datalog compilation source audit — 2026-12-09

Status: **PRIMARY-FORMAL-SOURCE CROSS-READ; HIERARCHICAL FIXTURE EXECUTION PASS; NO BENCHMARK DATA.** This provides an independent formal description and a separate executable route for selected ground fixtures, not evidence that BoardgameQA's solver uses it exactly.

## H / T / D / C / U

- **H:** A second paper by Maher gives a metaprogram/compilation whose rule treatment can independently check the ground prototype's defeater fixture and inform a conformance implementation.
- **T:** Read the primary metaprogram clauses and formal correctness results in Section 5–7, then independently encode ground c1–c8 clauses and execute them under clingo on the authored suite. Compare three closures and 11 query labels to the direct prototype and hand expectations.
- **D:** Source review is useful if it identifies defeater placement and proves compilation correspondence; executable fixture cross-check passes only if generated programs are stratified, each has one stable model, all closures match, and all labels match.
- **C:** The paper's author is also a coauthor of the foundational logic; this is an independent formal presentation but not an independent implementation. It does not verify our code or the BoardgameQA solver mapping.
- **U:** No implementation code artifact was located in the paper's inspected content. Clingo is a stable-model engine rather than a general WFS engine; the finite-ground programs are checked for stratification so its stable models coincide with WFS on these cases. General theories, non-hierarchical/cyclic cases, runtime, and benchmark mapping remain open.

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
2. The direct prototype and the c1–c8 Datalog metaprogram have now been executed as separate routes and agree on all 11 authored query decisions. The suite still needs independent human review; its answers and the specialized encoding are hand-authored, so do not label the oracle fully validated.
3. BoardgameQA's paper describes its solver as “based on” Maher et al. (2020). This 2021/2023 compilation paper concerns the same `DL(∂||)` proof theory but does not prove the benchmark used this metaprogram or its exact label adapter.
4. No performance claim follows from the paper's asymptotic size result. A local executor comparison would need to include grounding, compilation, query strategy, full-path runtime and memory, and an appropriate modern lightweight baseline.

## Executable c1–c8 cross-check

The [attempt002 report](../results/boardgameqa_datalog_clingo_20261209_attempt002/README.md) specializes c1–c8 to nine authored ground theories and executes them with clingo 5.8.0. Each input rule-dependency graph is acyclic, and a checker validates an atom-level stratification of the generated ground program. All nine have exactly one stable model; Δ/λ/∂ closures match the direct prototype, and all 11 query labels match. For stratified normal programs stable and well-founded semantics coincide. The first harness attempt crashed from using an expired clingo model handle and is preserved as [attempt001](../results/boardgameqa_datalog_clingo_20261209_attempt001/README.md); attempt002 fixes it and is byte-for-byte reproducible.

The preregistered [F9/F10 extension](../results/boardgameqa_datalog_clingo_20261209_attempt003/README.md) adds a superior pro-rule defeating an applicable defeater and an unsupported opposing body. Both match hand expectations and the direct implementation under one-model stratified c1–c8 execution. This broadens selected fixture coverage but remains authored mechanics-only evidence.

Clingo 5.8.0 (MIT), cffi 2.1.1, and pycparser 3.12 were installed only under `/tmp/legacy_revival_clingo_5_8_0`; no project dependency file changed. This tests the metaprogram mechanics on a narrow hierarchical fixture set. It is not a generic WFS execution result, performance test, benchmark oracle validation, or BoardgameQA solver correspondence.


Overall research goal: **ACTIVE / NOT COMPLETE**.
