# R838 | How many revisions repay the initial build?

[Prospective design](../../research/R838.md) · [Raw passes](runs.jsonl) · [All checkpoints](summary.json)

With 32 supplied replacements per revision, sharing frozen predecessor
buckets reached the 2× target against both rebuilds at the registered
eighth revision (**PASS**). The first observed crossing was revision two,
an exploratory observation specific to these streams.

|Revisions completed|Lazy rebuild ms|Hybrid rebuild ms|Patch ms|Lazy / patch|Hybrid / patch|
|---|---:|---:|---:|---:|---:|
|0|0.692|0.710|0.689|1.00|1.03|
|1|1.475|1.429|0.831|1.78|1.72|
|2|2.155|2.163|0.947|2.28|2.28|
|8|6.297|6.427|1.506|4.18 [3.74,4.63]|4.27 [3.81,4.72]|
|16|11.926|12.086|2.280|5.23|5.30|
|16 plus final release|12.010|12.124|2.335|5.14|5.19|

Times are cumulative means of five-pass per-graph medians. Brackets
give 97.5% paired seed bootstrap intervals per primary comparison.
Summary prefixes 0–16 include initial build and six answers for every
version, row copies and reference release of superseded plans. Entry 17
also drops the last plan and graph. Raw ns triples give min/median/max
across passes and graphs. Release means dropping references in CPython,
without a claim of RSS recovery. The input graph, supplied edits and
answers remain externally held. Rebuilds skip delta preparation.
No input parsing, edit discovery, concurrency or generation cost is
modeled. These structures use the common R595 symbolic table.

All 768 forced changes flipped the target answer. Independent path
enumeration checked six answers on each of 816 graph versions for each
method. Patched ordered buckets matched fresh compilation on every edit
batch. The three graphs per seed have different concentrations and
partly confounded degrees. The isolated witness and fixed origins could
make this easier than changes to connected paths. R836's failed RSS
gate remains in force. No inference on natural language or H1/H2/H3.
The next control should vary connected facts and compare acquired
structures with gold inputs while keeping the executor fixed.

## Reproduce

Runner 561f3588, Linux AMD EPYC 9V74, CPython 3.12.14, integer masks,
one CPU, clock uncontrolled, cyclic GC disabled during timing, batch one
graph. NumPy version recorded in summary. Run from repository root
with assertions enabled. To audit only, copy runs.jsonl into the empty
directory in place of the measurement command.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
taskset -c 2 python scripts/r838.py "$D"
python scripts/check_r838.py "$D"
~~~
