# R366 · The catalogue is a construction cost

[Registration](../../research/R366.md) · [Raw tables and repetitions](tasks.jsonl)
· [Native processes](meta.json) · [Costs and intervals](summary.json)

Run `bash scripts/replay_r366.sh /tmp/new-r366` from a full checkout
with the R365 archive, R355 S fits and summary, R181 archives for
test helper imports, Linux AVX2/POPCNT, GCC/G++, Python, NumPy and
SciPy. Collection 9f5fce8 fixed a missing memory header before any
measurement. R365's 384 synthetic graphs and answers are reused.
Test strings are fresh uniform length-70 binary words (key + 966000000).
No new optimization. Single pinned CPU, 2300 MHz snapshot, clock
uncontrolled. One native process per mode per 128-task block, shuffled
order. Three blocks use 35501–3 fits. All times in ns unless marked.

## Construction

C builds the R314 catalogue, repeats R364 panel pruning, checks
every R361 adaptive question against the recorded trace before
consuming its answer, then selects with R348. M uses the same
48 signed observations in a frozen float32 511–128–55 slot MLP.
The native implementation skips zero inputs. Independent Python
checks reproduced all 384 MLP decodes. C reproduced all archived
tables. Both emit 11 bytes.

|Mode|Resident structure bytes|Worker peak KiB range|Exact / 384|Word %|Charged s|
|---|---:|---:|---:|---:|---:|
|C catalogue|24,276,524|26204–26212|368|99.550|2.225|
|M decoder alone, supplier charged in time|290,524|2220–2236|0|58.854|2.205|

M−C accuracy −40.70 points (99% paired interval −42.53 to −38.85),
FAIL at −1 point. C catalogue size is build314's allocated index
capacity including direct column map. M size is its float32 parameters.
C index build and initialization took 338.4 ms across three processes,
retrieval 1213.8 ms, adaptive acquisition 397.1 ms, final selection
24.3 ms. M decode took 1.71 ms total. With a shared supplier,
2.196 s precedes either decoder. M cannot claim its isolated footprint
as the complete active pipeline. Combined peak was not measured.
M including historical corpus and fitting costs reaches 21.524 s.

Charges combine current native stages, one median execution per task
and historical R365 first-pass prefix and calibration times (246.2 ms).
The native workers consume prepared arrays. Reply simulation after
the prefix, archive I/O, payload preparation, validation, compilation
and process startup are outside these charges. This is a component
estimate across sessions. Worker wall_ns separately includes pipes,
startup and all seven executions. VmHWM and VmRSS are Linux process
measurements, not model bytes. The Python driver is excluded.

## Deployment with the same learned function

T loads the selected C table. N is its exact float32 recurrent encoding:
two 5 × 5 transition matrices and five output weights. Starting from
one-hot state zero, multiply by the matrix indexed by each binary
symbol. Each row has a single one at the destination, so induction
preserves the exact state. The final dot product with the acceptance
bits equals the table answer. N is a compiled execution control,
not an independently trained neural baseline. Neither worker builds
the catalogue or invokes a generator.

|Mode|Artifact bytes|Worker peak KiB|Median batch µs|Strings/s|
|---|---:|---:|---:|---:|
|T integer lookup|11|1928–1932|13.551|9,522,079|
|N recurrent|220|1932|69.242|1,815,008|

N/T was 5.246× [5.168, 5.342], PASS for the registered 2× execution
test. Each measurement includes traversal and output for 128 already
encoded strings. Sum task medians over seven passes. Conversion and
loading are excluded. The test verified 196608 labels and 1536
product comparisons (N uses T's equivalent table for the product).
Intervals resample 16-task cohorts within seed, conditional on this
archive. The dense kernel is one implementation. No conclusion about
optimized neural controls, real tasks, teacher parity or project H2/H3.

Keep table execution for this workload. Next compare a catalogue-free
constructor on input logs collected without the bank, testing whether
the same 48-question budget can eliminate retrieval dependency.
