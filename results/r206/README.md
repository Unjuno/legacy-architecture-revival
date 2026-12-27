# R206 · When does targeting beat broad coverage?

[Registered design](../../research/R206.md) at 5fb51f8. Synthetic reversed five-state DFA reconstruction, 256 scored tasks per seed after reserving 64. Proposal histories and all 960 accepted tasks were checked by block, including pool reconstruction, query selection, noisy answers, short-prefix agreement and language equivalence by product search. See proposals, tasks, runs, scores and [allocation keys and intervals](summary.json).

|Policy after 48 answers|Extra answers|Exact /768|Fixed / broke vs D|Construction s|
|---|---:|---:|---:|---:|
|D stop|0|642|0 / 0|7.427|
|R random expectation|2304|675|33 / 0|7.493|
|One random draw|2304|671|29 / 0|7.500|
|E three each|2304|691|52 / 3|7.515|
|Q eight for highest competing mass|2304|730|88 / 0|7.541|
|A eight each|6144|730|88 / 0|7.604|

Q captured every observed eight-probe correction. Among the 480 unselected tasks neither extension changed correctness. Among the selected tasks going from three to eight fixed 7, 15 and 17 more with no reversals. Thirteen of the remaining 38 failures lacked the target in the frozen 1024 candidates. More queries alone cannot recover these under this decoder. Test pool refresh separately on new targets before paying for more observations.

|Seed|Q minus expected R, pp|Q minus E, pp|
|---|---:|---:|
|20601|2.93 to 8.06|0.78 to 5.08|
|20602|6.10 to 11.72|2.73 to 8.98|
|20603|4.39 to 9.77|3.52 to 10.16|

H06 **UNCERTAIN**. Paired 97.5% bootstrap intervals with reallocation clear the 1 pp threshold against random. The first equal-coverage lower bound misses it. Q saved 62.5% of A's incremental answers on these samples. Equality of observed scores does not establish equivalence on new tasks. No generative model was involved. H1/H2/H3 NOT_RUN here.

Times sum one scan and initial extension per task plus policy extensions and measured allocation for Q and the draw. R weights each extension by 96/256 without draw overhead. This offline replay omits storage across the batch, instrumentation, validation, setup and synthetic preparation (see meta.json for common stages and process peak). E ran before A so caches may favor A. No wall-time or deployment advantage inferred. Single runner thread, one task per search, allocation batch 256, byte models and int64 mass, uncontrolled clock, Xeon Platinum 8573C, GCC 14.2, Python 3.12.14, NumPy 2.3.5. Independent checker uses three processes.

From repository root with prior results present:

```sh
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
g++ -std=c++17 -O3 -Wall -Wextra -mpopcnt -shared -fPIC "$d/r185.cpp" "$d/r186.cpp" -o "$p/search.so"
python "$d/r206.py" "$p/run" "$p/search.so"
python scripts/check_r190.py "$p/run"
python scripts/r206_analysis.py "$p/run"
```
