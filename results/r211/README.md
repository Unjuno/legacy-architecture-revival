# R211 · Conditioning recovered losses but barely changed uniform results

[Protocol 4df9b00](../../research/R211.md). H06 **UNCERTAIN**. Keep uniform selection. Separate rank distributions improved over global weighting by 4/384, but beat uniform by just 1/384 (0.26 pp). Only task 21102031 changed correctness versus uniform. Every other policy also solved this task, including the untrained rule.

|Seed|Uniform|Global|Fallback|Rule|Conditional|Conditional minus uniform, pp|Conditional minus global, pp|
|---|---:|---:|---:|---:|---:|---:|---:|
|21101|120|120|120|120|120|0 to 0|−2.34 to 2.34|
|21102|126|127|127|127|127|0 to 3.13|0 to 0|
|21103|122|118|121|121|122|0 to 0|0 to 7.03|
|All|368|365|368|368|369| | |

Central 97.5% paired bootstrap intervals. Degenerate intervals indicate no observed switches. The small sample cannot rule out rare differences. Among 44 initially tied tasks conditional gained three over global and changed zero correctness decisions against uniform. Among 340 unique leaders it gained two and lost one against global, gaining one against uniform. See [subgroups](ambiguity.json) and [overall switches](summary.json).

## Controlled change

Use R210's 1152 archived rank labels from R207–209. Split by initial tie, omit missing top-16 targets and add one vote per rank per group. Conditional uses the appropriate histogram at each of the last eight steps. Global uses R210 weights. Fallback and rule use uniform on ties and respectively global and R194 analytic weights otherwise. All five use the same 48 observations, 5% step noise, two-leader split and original 1024-candidate decoder. Fit groups are fixed at 48, so applying the gate later assumes transfer. Only questions are generated. H1/H2/H3 NOT_RUN.

Nine of 15 conditional failures had no target in the frozen list. Even perfect probing with this decoder could gain at most six more recoveries on this sample. Next prioritize a direct structure generator versus classical reconstruction at a smaller observation budget, where per-task search cost and the quality gap both matter.

## Costs and checks

Summed construction stages took 4.254 s uniform, 4.297 global, 4.282 fallback, 4.308 rule and 4.284 conditional. Incremental regrouping took 0.221 s. Including the archived 15.296 s rank extraction charges 15.517 s offline (40.41 ms per task at 384 tasks) or about 19.801 s with conditional construction. Historical task collection is excluded. No demonstrated per-task savings versus uniform. The two conditional tables occupy 128 bytes as int32. The experimental harness also holds the global counts. Setup, shared peak and CPU are in [metadata](meta.json). Stage sums omit setup, outer dispatch, logging and verification. Fixed order global, conditional, fallback, rule, uniform and one pass per task limit timing claims.

Independent three-process replay checked exclusions, full shortlist digests, queries, noisy answers and product language equivalence. Archived score gaps independently verified the tie partition and both counts. Repeated aggregation matched both JSON reports byte for byte. Single runner thread, CPU batch one, byte candidates, int32 votes except int64 analytic rule, Xeon Platinum 8573C, uncontrolled clock, GCC 14.2, Python 3.12.14, NumPy 2.3.5. From root with prior results including [R210 fit](../r210/fit.json):

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
g++ -std=c++17 -O3 -Wall -Wextra -mpopcnt -shared -fPIC "$d/r185.cpp" "$d/r186.cpp" -o "$p/search.so"
python "$d/r211.py" "$p/run" "$p/search.so"
python scripts/check_r190.py "$p/run"
python scripts/r211_analysis.py "$p/run"
```
