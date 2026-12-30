# R866–868 | Reusing a query bank across graphs

[Factorial design](../../research/R866.md) · [Results](summary.json) ·
[Bank design](../../research/R867.md) · [Results](../r867/summary.json) ·
[Acquisition design](../../research/R868.md) · [Results](../r868/summary.json)

Compile output positions when the same 175 sorted triples recur.
At 16 graphs the benefit exceeded 2× even including one posterior
acquisition. Reacquiring the cutoffs on every graph reduced that
advantage to 1.33×. These are synthetic classical controls. No strong
neural teacher, model capacity or peak memory gate is settled here.

## R866 | Separate retrieval from Boolean evaluation

Mean session µs, 2,048 tasks. Both storage formats return identical
12-byte cutoff arrays from one in-memory SQLite statement. Include row
marshaling and graph conversion. All answers matched graph-set replay.

|Executor|12 ordered rows|One BLOB|
|---|---:|---:|
|Adjacency and degree|32.59|29.70|
|Input byte lanes|33.32|30.66|

Equal-weight storage saving 8.42% [7.48,9.46], **FAIL** vs 10%.
Input lanes added 2.69% [1.48,3.79], **FAIL**. Additive interaction
0.23 µs [−0.33,0.85] descriptive. This isolates two implementation
choices for eager access. R865's scalar access disclosed less information.

## R867 | Transpose the predicates

For each of 66 possible undirected edges store an integer with a one
at every answer position containing that pair. For each of 12 types
store the positions containing it twice or more. OR masks for present
edges while counting degrees. Then OR each type mask whose degree
meets its cutoff. This computes exactly the disjunction of enabled
causes at each position. Output width grows with query count. Only
the ordered triple list is fixed. Neither facts nor cutoffs enter the
compiler. Changing the order or membership requires rebuilding.

|Graphs|Adjacency µs|Input lanes µs|Output masks µs|Adjacency / output|
|---:|---:|---:|---:|---:|
|1|34.24|41.12|68.47|0.50|
|4|141.11|147.61|93.54|1.51|
|8|297.29|308.03|124.27|2.39|
|16|623.17|630.04|185.90|3.35|

**PASS** at 16, paired 95% interval [3.18,3.54]. Other prefixes
descriptive. Includes packed SQL retrieval per graph and 57.34 µs
mean output compilation per bank. Controls receive fixed grammar
in advance. Includes answer construction, excludes final teardown.
A one-off bank doubled elapsed time relative to adjacency.

## R868 | Learned rules instead of stored cutoffs

Fit the R854 shared prior on 1,024 seven-type tasks per seed.
A twelve-type task supplies three signed probes per type. In stable
mode the first probe set and its true cutoffs apply to all 16 graphs.
In changing mode each graph has its own task. All 16 share the query
bank. No SQL in this study. Times include posterior inference, bank
compilation and all answers. Both implementations matched independent
posterior and graph replay on all 179,200 outputs per mode.

|Mode|Adjacency µs|Output masks µs|Speed ratio [97.5%]|Repeated accuracy|
|---|---:|---:|---:|---:|
|Stable|555.06|204.64|2.71 [2.62,2.80] PASS|99.63%|
|Changing|1504.72|1134.24|1.33 [1.30,1.36] FAIL|99.52%|

The 261 and 342 errors among 71,264 repeated requests per mode arose
upstream. Different latent assignments prevent interpreting their
difference as an executor effect. Median common offline data generation
11.74 ms and fitting 0.85 ms per seed, excluded from online numbers.
No external acquisition cost measured. Next test partially changing
query banks including edit detection, rebuilding and correctness.

## Reproduction

Runners d779696d, 4a772706 and 20984f44. AMD EPYC 9V74, Linux,
uncontrolled clock, CPU 2, CPython 3.12.14 integer bitsets, SQLite
3.53.1, float64 posterior and NumPy 2.3.5 analysis. Four Latin rotations
per task in R866, all six orders per panel in R867, three reverse pairs
per mode in R868. Report ratios of mean task or panel medians with
10,000 resamples of 64 whole seeds. All three archived summaries and
the preceding R865 summary replayed byte for byte.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for n in 866 867 868; do
  D=$(mktemp -d)
  taskset -c 2 python scripts/r$n.py "$D"
  python scripts/check_r$n.py "$D"
done
~~~

For replay alone copy each runs.jsonl.gz to a separate empty directory
and run its checker with assertions enabled. Facts regenerate by seed,
family and index. R866 arms 0–3 are table row order, left to right.
R867 arms 0–2 are adjacency, input lanes and output masks. Each trial
stores cumulative ns after setup and graphs 1/4/8/16, then answers.
R868 trials store panel ns and answers. Offline ns are generation
and fit. Summary ranges give minimum, median and maximum of medians.
