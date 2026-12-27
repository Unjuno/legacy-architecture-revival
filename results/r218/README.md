# R218 · Two adaptive questions did not beat precommitment

[Protocol 9ed6c27](../../research/R218.md). **H06 FAIL** under the registered allocation. The upper bounds against fixed questions were all below +1 pp. The pair contrast alone remains uncertain. This is a limit of the tested allocation and split rule.

|Policy|Tasks queried|Extra answers|Exact /768|Fixed / broke versus baseline|
|---|---:|---:|---:|---:|
|Structural consensus|0|0|336|0 / 0|
|One per pair|118|118|377|41 / 0|
|One per larger tie|118|118|361|25 / 0|
|Two fixed per larger tie|59|118|363|28 / 1|
|Two adaptive per larger tie|59|118|363|28 / 1|

Three new synthetic five-state blocks, 40 common noisy answers per task. Within each block the even budget is bounded by both stratum sizes. Prefer smaller ties, then input order. The first question maximizes minority votes. For the second, fixed maximizes summed minority votes across both branches. Adaptive optimizes only the observed branch and falls back to fixed for singletons. Both decode by minimum extra mismatches then structural rank. All questions share noise by step. See [selected keys](plans.json).

|Seed|Budget|Adaptive minus pairs, pp|Adaptive minus fixed, pp|
|---|---:|---:|---:|
|21801|42|−5.86 to 1.56|0 to 0.78|
|21802|42|−5.08 to 1.56|0 to 0|
|21803|34|−4.30 to 1.95|0 to 0|

Central 97.5% paired bootstrap intervals recompute allocation, so resamples can include different tasks. Degenerate endpoints reflect sparse variation.

## Why the intervention disappeared

Of 59 selected tasks, 55 were triples. Any nonconstant first split on three tables leaves one singleton and one pair. The singleton contributes zero minority votes to every second question. Therefore optimizing the sum gives exactly the pair's optimum, including tie order. The fallback also uses this optimum. Across all 59 tasks only three questions changed and no final table changed.

[Exploratory strata](strata.json) use all potential outcomes, outside the matched budget. Among 61 triples both policies solved 42, with identical questions. Among 47 four-way ties adaptive solved 35 versus 33 fixed. Among 233 ties of five or more it solved 51 versus 57. Test four-way ties independently with a precommitted pair of words optimized jointly for four distinct response patterns. Do not infer general adaptive superiority. No H1–3 or teacher test.

## Reproduction

Shared warm stages summed to 7.550 s. Selected extra stages added 24.8 ms for pairs, 36.5 ms for broad, 35.7 ms fixed and 34.9 ms adaptive. The runner evaluated all potential outcomes. These replay sums include both second-word plans for each two-question arm and exclude sorting tasks, diagnostic random queries, logging, verification and external label latency. Fixed order, one pass, batch one, single thread, Xeon Platinum 8573C, uncontrolled clock, GCC 14.2, Python 3.12.14, NumPy 2.3.5, byte tables and integer counts. See [metadata](meta.json) and [stage sums](summary.json).

Independent three-process enumeration checked digests, minority scores via absolute margins, answers, product equivalence and triple invariance. Scalar sorting verified selected tasks. From root with prior results:

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
g++ -std=c++17 -O3 -Wall -Wextra -mpopcnt -shared -fPIC "$d/r185.cpp" "$d/r186.cpp" -o "$p/search.so"
python "$d/r218.py" "$p/run" "$p/search.so"
python scripts/check_r190.py "$p/run"
python scripts/r218_analysis.py "$p/run"
python scripts/r218_audit.py "$p/run"
```
