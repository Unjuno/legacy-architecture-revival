# R864–865 | Ask for a decision or infer a population?

[R864 plan](../../research/R864.md) · [Summary](summary.json) ·
[R865 plan](../../research/R865.md) · [Bulk control](../r865/summary.json)

Use packed retrieval if all cutoffs already exist and can be read together
locally. If only Boolean evidence is available, one probe per unresolved
type suffices for exact answers. With no online evidence, population
selection improved on local inference in this synthetic workload.

## R864 | Different evidence budgets

All methods receive 36 signed observations per task, the current graph
and 175 queries. Among 2,048 tasks the following accuracies cover
141,765 repeated-type queries. Distinct-type queries are fixed by the
graph. Times are means of three-repeat task medians, including decision
logic, logged SQL calls when needed, and output.

|Policy|Accuracy %|Extra Boolean calls per task|Session µs|
|---|---:|---:|---:|
|Local interval median|97.741|0|40.90|
|Population likelihood|98.366|0|63.47|
|Probe A/B disagreement|98.498|0.0361|93.98|
|Probe every unresolved type|100|0.8970|36.37|

Exact resolution **FAIL** on 2× speed despite perfect answers. Speed
ratio 1.745 [1.703,1.788]. It fixed all 2,317 likelihood errors with
1,837 calls. With equal per-call extra delay the time advantage vanishes
at 30.21 µs extra per Boolean read (mean session saving divided by
mean calls). This projects latency only, excluding offline costs.
Disagreement **PASS** on quality and calls. Its 74 calls fixed 187 errors
with no regressions, +0.132 pp [0.089,0.179], mean calls interval
[0.028,0.045]. Running two posterior models made it the slowest.
Agreement can still be wrong.

Only likelihood consumes the 1,024 seven-label training examples per
panel. It selected correctly on 128/128 panels. Median synthetic
generation plus histogram construction took 4.304 ms, selection 10.33 µs.
Spread over 16 tasks, those two medians imply about 270 µs extra per
task, highly dependent on reuse. These are simulated complete cutoff
labels, not equivalent to Boolean observations. Shared catalog setup
13.07 ms included grammar generation. Source population 13.49 ms.
No human labeling price or network latency was assumed.

The executor groups repeated-type requests that lack a positive cross
edge. Every request in a group depends on the same degree comparison.
Observed thresholds can settle it by monotonicity. Otherwise the full
support of both priors permits either outcome. With only independent
single-type Boolean probes, each uncertain group needs one answer to
guarantee exact output. This lower bound does not apply to bulk reads.

## R865 | Exact controls on fresh inputs

|Access and execution|Mean SQL calls|Session µs|
|---|---:|---:|
|Scalar comparison on demand|0.895|33.38|
|Packed cutoffs on first demand|0.429|32.73|
|Packed cutoffs immediately with byte lanes|1|31.50|

All 358,400 answers per arm matched independent graph logic. Scalar
**FAIL** for 10% savings, taking 5.95% longer [5.32,6.55]. Delayed
bulk saves calls, not local time. Its projected crossover against eager
bulk is about 2.15 µs additional delay per SQL request. Packed retrieval
discloses all twelve cutoffs in one row. It is not interchangeable with
restricted Boolean access. Eager also uses a different executor, so the
comparison is between complete paths. No decomposition of storage and
kernel effects. R865 counts calls without recording individual traces.
Setup 1.88 ms, scalar population 14.18 ms, packed population 2.32 ms.
These are one-time observations. Next cross storage and execution under
matched information before attributing gains to either component.

## Reproduction

Runners 95537967 and 3bd62fc3. Linux AMD EPYC 9V74, uncontrolled clock,
CPU 2, CPython 3.12.14, SQLite 3.53.1 in memory, NumPy 2.3.5, float64
posterior weights and integer output masks. R865 uses all six orderings
once per task. Each study resamples 64 paired seed blocks 10k times.
No neural model, real semantic task, power, RAM or teacher verdict.
R863 and compressed R864 summaries replayed exactly.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for n in 864 865; do
  D=$(mktemp -d)
  taskset -c 2 python scripts/r$n.py "$D"
  python scripts/check_r$n.py "$D"
done
~~~

For audit copy each metadata file and gzipped JSONL into a separate
fresh directory and run its checker with assertions enabled. Inputs
regenerate by seed, family and task index. Trial arrays give ns, hit
mask and either Boolean call traces (type, degree, response) or SQL
count. R865 mean columns are scalar, delayed, bulk times followed by
calls in that order. Time ranges are min/median/max task medians.
