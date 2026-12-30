# R849–851 | When does converting the input pay?

[First design](../../research/R849.md) · [R849](summary.json) ·
[Fused control](../../research/R850.md) · [R850](../r850/summary.json) ·
[Batch design](../../research/R851.md) · [R851](../r851/summary.json)

For fresh lists and five requests, read visible and packed values
directly. At 175 requests on the same input, compile predicates once
and convert the visible list once per session. This is a synthetic
Boolean result with one in-memory SQLite read. No generated model,
semantic teacher, RAM or energy comparison.

## Three prospective tests

* **R849 FAIL.** At eight missing edges conversion saved 42.3% versus
  R848 eager and 38.4% versus its gate, but only 7.93% [7.35,8.43]
  versus a merged short-circuit loop. R848 arms include a wrapper call.
* **R850 FAIL.** At 48 missing edges conversion saved 18.78% versus
  merging. A fused loop avoids building the whole array and needs
  2.268 µs versus 3.286 µs for conversion. Conversion took 44.87%
  longer [43.15,46.57]. At eight it took 10.99% longer.
* **R851 PASS.** At 175 requests conversion cleared the 10% gate versus
  the fused control. The shorter prefixes are descriptive. These points
  do not identify an exact crossover or a scaling law.

R851 mean task-median µs, 12 types, 48 missing edges, 512 tasks per row.
Savings compare per-session conversion with fused evaluation.

|Distinct queries|Fused|Convert|Preencoded|Savings [95%]|
|---|---:|---:|---:|---|
|5|2.166|3.080|2.094|−42.18% [−43.91,−40.56]|
|35|7.996|7.099|6.048|11.21% [9.90,12.50]|
|175|37.640|29.244|27.518|22.31% [20.77,23.64]|

The preencoded arm excludes a separately timed 1.941 µs mean input
encoding per graph. Do not add this isolated measurement to the inline
arm. R851 shared grammar setup took 1.284 ms, additional compilation
0.685 ms and source population 7.570 ms. Charging all extra compilation
for both grammar sizes to 175-query sessions gives a projected 82
sessions to recover setup at 8.396 µs saved each. This assumes stable
times and no rebuilds. Query sampling, input masking and DB setup are
outside the session, which includes retrieval, conversion when specified,
predicate evaluation and output mask construction.

## Mechanism and verification

Use the R846 grammar. A positive edge occupies the low bit of its byte
in a little-endian integer. Visible and hidden positives are disjoint.
OR combines them. Intersecting with a triple's cross mask tests any
matching relation. If none matches, two set bits among the remaining
incident positions satisfy the degree rule. The fused loop tests the
same conditions with early exits. The lane representation retains byte
spacing and assumes trusted binary inputs. Its integer operations scale
with word count. It does not compress to one bit per edge.

R848 archived summary replayed. Independent adjacency sets checked
every recorded answer. R849 and R850 additionally exercised all 1,024
five-type worlds and 35 triples, including two complementary visibility
patterns for fused evaluation in R850. R851 verified nested requests
and all six trial orders. The first R851 launch at b87124c9 stopped
before any measurement because a timer shadowed the ready function.
Startup metadata and zero-row file remain under ../r851/startup.
Renaming the function fixed it without changing the protocol.

## Reproduce

Runners 42b2c752, 9f6d81c0, 2750d7fe. Linux AMD EPYC 9V74, clock
uncontrolled, CPython 3.12.14 integers, SQLite 3.53.1, one CPU,
NumPy 2.3.5 for analysis. JSONL tasks contain full evaluation input,
hidden indices and requests. Trial values are ns and output bitset.
Summary ns ranges are min/median/max over task medians. Columns follow
runner arms with separate encoding last in R849 and R851. R851 reuses
one encoding across prefixes. Intervals resample 16 paired seed blocks.
Next compare bit predicates and fused execution on fresh learned rules
to separate acquisition quality from representation cost.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for n in 849 850 851; do
  D=$(mktemp -d)
  taskset -c 2 python scripts/r$n.py "$D"
  python scripts/check_r$n.py "$D"
done
~~~

For audit alone copy the corresponding runs.jsonl into an empty
directory and execute only its checker. All summaries replayed exactly.
