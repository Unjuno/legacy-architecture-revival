# R179 · More candidates help when there is time to distinguish them

**UNCERTAIN** under the [preregistered H06 rule](../../research/R179.md) at 457ab3f. On 384 new synthetic five-state languages, E256 improved exact recovery by 4.69 percentage points over L64 with 21 wins, 3 losses and 360 unchanged. No block established the required three-point lower bound. The result does not establish H2 or H3.

All arms use 56 calls with the same 5% noise draws at corresponding positions. E freezes a ranked list after 40 observations and asks 16 adaptive questions. L freezes after 48 and asks eight. The initial 24 queries use R152, followed by the same random prefix within each task. The 64 candidates are the first 64 of 256. Every adaptive query separates the current best two while balancing votes among the best 16. The final minimum-error table uses the initial ordering to resolve ties. It needs 11 bytes as uint8 and no generator calls.

|Block|E64 exact|E256 exact|L64 exact|L256 exact|E256 minus L64 pp [95%]|
|---|---:|---:|---:|---:|---|
|17901|112|118|112|112|4.69 [0.78,9.38]|
|17902|118|125|117|119|6.25 [1.56,10.94]|
|17903|115|121|117|117|3.13 [0.00,7.03]|

Each row has 128 tasks. Percentile intervals use 10000 paired task resamples per block. Few discordant outcomes make the intervals discrete. The population excludes all R176 and R178 five-state transition topologies and repeats within R179. State count is known. Results do not generalize automatically to other grammars or noise levels.

|Arm|Included|Exact /384|Exact %|Exact given inclusion %|Uniform length-68 %|Mean adaptive stage ms|
|---|---:|---:|---:|---:|---:|---:|
|L64|358|346|90.10|96.65|99.09|3.72|
|L256|373|348|90.63|93.30|99.20|5.74|
|E64|348|345|89.84|99.14|98.64|4.09|
|E256|370|364|94.79|98.38|99.47|6.05|

## Where the gains occurred

With 16 adaptive calls, widening recovered 19 of the 22 newly included languages and lost no previous successes. With eight calls, widening recovered just 3 of 15 newly included languages and lost one previous success. Conditional success alone mixes different populations. Moving earlier at width 64 yielded 10 wins and 11 losses, versus 20 wins and 4 losses at width 256. These contrasts are descriptive. E256 still excluded 14 targets and failed selection on six. A next test should refresh the shortlist midway using the same 56 observations, charging the second scan against a single wider scan.

## Costs and checks

Xeon Platinum 8573C, uncontrolled clock, one thread, GCC 14.2 with POPCNT, Python 3.12.14, NumPy 2.3.5, scikit-learn 1.8.0. Integer candidate scoring, float64 backward recursion for length-68 accuracy. Shared task generation 92.48 ms. Decoder wall time including startup and pipes for 384 tasks was 13.055 s early and 12.452 s late. Maximum child RSS 156204 KiB. Search CPU ms min/median/max excluding setup were 18.68/23.75/72.33 early and 20.66/25.17/49.12 late. Adaptive stages measured once per task in randomized order include the response simulation. Both widths share the 256 search. These are stage measurements, without standalone narrow search, validation, intermediate file loading, deployment, energy or lifecycle comparisons.

tasks.jsonl holds the first 48 potential responses and all flip bits. E receives only the first 40 responses followed by answers to its own questions. search40.txt and search48.txt follow R178 format with 256 candidates. decisions.jsonl records adaptive traces, selected rank and nanoseconds. scores.jsonl gives inclusion, exact equivalence, length-68 accuracy and adaptive milliseconds per arm, plus decoder CPU milliseconds by prefix. audit.json includes secondary paired counts and timing ranges.

The checker validated splits, noise, candidate minimality and scores, all adaptive choices, and product equivalence against canonical identity. It reproduced both complete top-256 rankings for the first task of each block by independent exhaustive scoring. Other shortlist boundaries rely on the decoder. R178 was rerun after sharing its sampler, decoder and query policy. All tasks, ranked candidates, traces and selections matched the archived run excluding timings.

## Reproduce from the repository root

```sh
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
g++ -Wall -Wextra -O3 -mpopcnt "$d/r179.cpp" -o "$p/decode"
python "$d/r179.py" "$p/run" "$p/decode"
python "$d/r179_queries.py" "$p/run"
python scripts/check_r179.py "$p/run"
```
