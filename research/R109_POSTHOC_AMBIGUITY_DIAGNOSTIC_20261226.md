# R109 post-hoc observation ambiguity diagnostic

Status: **EXPLORATORY / POST-HOC / TEST ALREADY OPENED**. This diagnostic is planned after the registered R109 test results were inspected. It is not a preregistration, new test, model-selection step, or confirmatory claim.

## Question and hypotheses

- **H:** The R109 direct-MLP failure has at least two separable components: (i) a finite set of 12 membership observations may leave multiple consistent canonical DFA structures; (ii) the MLP may fail to reproduce even the observed labels. Exhaustive enumeration of the registered three-state grammar can measure these separately.
- **T:** Reuse the 154 already-evaluated R109 test tasks, their frozen 12 observations, and saved MLP outputs for seeds 11/22/33. Independently enumerate the 1,028 canonical minimal three-state DFAs. For nested prefixes of the saved observations at k = 0, 1, 2, 4, 8, 12, record candidate-set size, whether the target is included, whether it is uniquely identifiable, and whether the lexicographically first candidate is functionally equivalent to the target. Cross-tab these results with saved MLP observed-fit and equivalence outcomes. Do not fit, tune, or alter any predictor.
- **D:** Descriptive census only. A task is identifiable at k iff exactly one grammar member satisfies the first k observations. The target-in-candidate-set check must be 154/154 at every k; otherwise the diagnostic implementation or source alignment is invalid. Report counts and distributions, not population confidence intervals.
- **C:** Test-set reuse can invite post-hoc interpretation; order of the saved observations is not a randomized query-acquisition policy; membership examples may be non-identifying even when a model can exploit task-family priors; the declared finite grammar and canonicalization may make ambiguity look different from an open-ended structure space.
- **U:** The 154 test structures are a complete census of this already-opened synthetic split. No inferential CI is appropriate for this diagnostic. It does not estimate new-task performance, information-theoretic limits beyond this grammar, or the causal share of model training versus representation failure.

## Measurement and boundaries

For each k, use the first k observations in the immutable row order. Enumerate all grammar structures consistent with those observations. `candidate_count == 1` is structural identifiability within this declared grammar. Candidate-set coverage and first-candidate equivalence are separate. MLP fit/equivalence are taken from the frozen metrics file and are not recomputed by a learned model. The diagnostic may establish that ambiguity exists and that model predictions often contradict observations; it cannot establish which factor caused the trained MLP to fail.

## Reproduction

```bash
python experiments/faustus_minimal/dfa_reconstruction/ambiguity_diagnostic.py \
  results/r109_dfa_direct_structure_20261226_attempt001/data.json \
  results/r109_dfa_direct_structure_20261226_attempt001/metrics.json \
  --out results/r109_posthoc_ambiguity_20261226_attempt001/diagnostic.json
```

The output must preserve per-task candidate counts and seed-level model comparisons. This is an exploratory audit of already-opened data; it cannot change R109's registered FAIL decision.
