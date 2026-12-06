# R2 WFA exact mechanics fixture

Status: **executed 2026-12-04; PASS**. All 127 registered strings match the independent path sum exactly. This remains a code-mechanics fixture, not a performance experiment or evidence of WFA advantage. The pre-implementation registration is preserved in Git history.

## H/T/D/C/U

- **H:** An implementation of the weighted-automaton evaluation equation in Balle et al. (2014) returns exactly the same sequence weight as an independently enumerated hidden-state path sum for every string over a two-symbol alphabet of length 0 through 6.
- **T:** Define a two-state, two-symbol WFA with fixed small integer initial/final vectors and transition matrices. Enumerate all 127 strings, including the empty string. Compare (1) iterative vector/matrix evaluation with (2) a separate exhaustive sum over all hidden-state paths. Record parameters, each sequence and both values.
- **D:** **PASS** if every integer output matches exactly and the empty-string case equals the initial/final dot product. **FAIL** on any discrepancy. No statistical threshold applies.
- **C:** The fixture uses hand-authored weights and is deliberately tiny. The independent path sum validates the evaluation equation, not the correctness of spectral parameter recovery or a production implementation.
- **U:** No learning, text, teacher, subword representation, stochastic normalization, quality, runtime, memory, H1, H2, H3, or historical-causation claims are tested.

## Source

Balle, Carreras, Luque, and Quattoni (2014), [“Spectral learning of weighted automata”](https://doi.org/10.1007/s10994-013-5416-x), *Machine Learning* 96, 33–63, §2. A WFA is `(α0, {Aσ}, α∞)` and maps `x1…xn` to `α0ᵀ A_x1 … A_xn α∞`.

## Reproduction

After the implementation commit, run `python experiments/wfa_minimal/exact_mechanics.py --out results/wfa_mechanics_20261204`. The runner must refuse to overwrite an existing result directory and record Python/runtime metadata and a checksum of its source.
