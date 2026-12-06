# R2 weighted-automaton exact mechanics fixture

**Status: PASS for the registered mechanics check only.** This does not test spectral learning, sequence quality, or computational efficiency.

The registered hypothesis was that the WFA evaluation equation from Balle et al. (2014) returns the same sequence weight as an independent hidden-state path enumeration. A hand-authored two-state WFA over `{a,b}` was evaluated on all 127 strings of lengths 0–6, including the empty string. The two methods matched exactly on all 127 cases; the empty-string value was 1, equal to `alpha0 · alpha_inf`.

Source: Balle, Carreras, Luque, and Quattoni (2014), [“Spectral learning of weighted automata”](https://doi.org/10.1007/s10994-013-5416-x), §2. The complete protocol is [R2_WFA_MECHANICS_PLAN.md](../../research/R2_WFA_MECHANICS_PLAN.md). The [runner](../../experiments/wfa_minimal/exact_mechanics.py) records all inputs and outputs and refuses to overwrite an existing directory.

Reproduce from the repository root:

```bash
python experiments/wfa_minimal/exact_mechanics.py --out results/wfa_mechanics_20261204/reproduction
```

The output directory contains every sequence/value pair, summary, source hash, and runtime metadata. No third-party corpus or external dependency is used. The working environment had Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0, x86_64 AMD EPYC 9V74, five exposed CPU cores; no `python2` executable. The fixture itself uses only the Python standard library. The historical author repository advertises a Python 2.7 requirement and its license scope is currently unverified, so it was not run or imported.

This validates only the algebraic scoring equation. Spectral recovery, stochastic normalization, basis selection, representation learning, real text, H1/H2/H3, latency, memory, and historical performance limits remain **NOT_RUN**.
