# ABD public evaluator source audit (2026-12-10)

## Outcome

`PARK_AS_PERFORMANCE_CANDIDATE_PENDING_UPSTREAM_CLARIFICATION_OR_FIX; SOURCE-LEVEL FINDING; NO PAYLOAD; NO TEST EXECUTION`.

The `abduction-v1.2` code has a concrete source-level mismatch in ABD-Partial training-world cost evaluation. The declared semantics and function names require the minimum abnormality cost over satisfying completions. The public evaluator instead calls the existential SAT validity checker and records the cost of the solver's first returned completion. That is not an optimization and may depend on solver/model choice. It can invalidate partial-regime parsimony gaps and any associated model comparison, while not by itself invalidating the existential validity bit. The exact magnitude and whether the published frozen cache was generated through the same path are unknown; no cache, benchmark, prediction or payload row was inspected.

## Source chain

Frozen source: official repository `SerafimBatzoglou/concept-synth`, release tag `abduction-v1.2`, dereferenced commit `e3a11edc1d757fe7a2d5a1dbb8e564e1e48d324b`.

1. `src/concept_synth/abduction/abd_b1_z3_checker.py:598-620` implements `check_abd_partial_validity`. After SAT, it evaluates `alpha(a)` in `solver.model()` and returns this as `cost`. Its own comment at lines 604-605 says the best-case cost is computed “For simplicity” using the found model. A satisfiable model is a witness to existence, not a minimum-cost witness.
2. The same checker defines `compute_abd_partial_alpha_best_cost` at lines 1339-1398+, constructing an Optimize objective to minimize the count of `alpha(a)` subject to the axioms. This is the operation the declared best-case semantics call for.
3. `src/concept_synth/abduction/evaluate_abd_b1.py:470-519` calls `check_abd_partial_all_worlds`, reports each returned `result.cost`, sums it, and subtracts `optCost`. It imports `compute_abd_partial_alpha_best_cost` but does not call it in this evaluation path. `check_abd_partial_all_worlds` at checker lines 1464+ simply aggregates the validity checker costs.
4. The release's source test `tests/test_abduction_smoke.py` compares selected partial/skeptical reevaluation to the frozen cache. Such parity can show that the public pipeline reproduces a cache, but it does not independently validate that the cost matches the minimum-completion definition. The source test itself reads payloads if run; it was not run here.

The release-artifact test checks file hashes/counts/schema. The smoke test's cache parity check is therefore a replay check, not an independent oracle for the definition of minimum completion cost. No release test was executed.

### Source-file hashes at the pinned commit

SHA-256 over the exact files returned by `git show <commit>:<path>`:

| Path | SHA-256 |
| --- | --- |
| `src/concept_synth/abduction/abd_b1_z3_checker.py` | `0c3e93aa32af91f2a27e90221d1297cf81d61cc9d3d92e3c821f5a8cccca4274` |
| `src/concept_synth/abduction/evaluate_abd_b1.py` | `873fdd012246d9c5f29594313eedee8c45fce642e1bc85d93bd34af1d97ff620` |
| `tests/test_abduction_smoke.py` | `3f796c632a88efaa7a1158ef6865104dcfea944a7b38b80efeec8121ff1a8f52` |
| `tests/test_abduction_release_artifacts.py` | `fc11d07f9539540f3843d5fd44c97994d190d50a0b5065202a9d69fdb763ab84` |

## H/T/D/C/U

- **H:** In an ABD-Partial case where two satisfying completions induce different `|alpha|`, the public evaluator's reported cost can exceed the actual best-case cost and may vary with solver behavior.
- **T:** Data-free confirmation requires no benchmark rows: construct an authored two-element world and a tiny theory with two satisfying completions, one inducing alpha cost 0 and one cost 1; independently enumerate the finite completions and compare (a) validity checker cost and (b) the declared Optimize helper. Then inspect the exact evaluation call graph and an upstream maintainer clarification or fix. Any later cache reproduction is a separately gated activity.
- **D:** Confirm the source-level defect if the independent completion enumeration finds different costs and the current public evaluator returns the nonminimum model cost. Clear the performance-candidate gate only after the canonical evaluation path computes the minimum and independent fixtures plus public tests verify that behavior, or the maintainers establish that canonical published cost reports used a distinct corrected implementation.
- **C:** It is possible all released ABD-Partial alpha formulas are completion-invariant in their abnormality count, or the published canonical cache was produced by another corrected internal pipeline. Neither possibility can be inferred without inspecting payload or upstream provenance. The code's stated generic semantics nevertheless do not guarantee cost invariance.
- **U:** No experiment or code test was executed. Whether the canonical paper tables/cache contain affected values is unknown. The issue is scoped to the generic public ABD-Partial evaluation route; do not generalize it to ABD-Full or ABD-Skeptical based on this finding.

## Decision

Keep ABD parked as a performance/evaluation candidate. Do not access benchmark payload or use its partial-regime performance numbers in this project until the upstream evaluation contract is clarified and the independent source-level fixture is written and passed. Structured reasoning remains a potentially distinct diagnostic, but this finding further weakens any immediate experiment case. The higher-priority gated property-inheritance / FAUSTUS-NatLog agenda is unchanged. Overall program `ACTIVE / NOT COMPLETE`.

## Data-free semantic counterexample probe

The preregistered exhaustive toy-world probe confirms that satisfying completion costs can differ: `[1,1,2]`, with best-case minimum 1 and a valid witness of cost 2. This establishes that an arbitrary satisfiable witness is not generically a substitute for minimization. It does not execute the upstream evaluator, show the specific solver returns the nonminimum witness, establish released-instance impact, or audit the frozen cache/paper tables. Protocol, script and raw result: [preregistration](ABD_PARTIAL_COST_PROBE_PREREGISTRATION_20261210.md), [runner](../experiments/abd_partial_cost/probe.py), [attempt001](../results/abd_partial_cost_probe_20261210_attempt001/README.md). ABD remains parked; no benchmark payload was accessed.
