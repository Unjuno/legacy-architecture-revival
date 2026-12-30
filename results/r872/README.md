# R872–874 | Avoiding spatial bias in query updates

[Spatial design](../../research/R872.md) · [Results](summary.json) ·
[Exclusion design](../../research/R873.md) · [Results](../r873/summary.json) ·
[Integrated design](../../research/R874.md) · [Results](../r874/summary.json)

For complete lists and a private mutable bank, count changes during
patching. This avoids both a separate density scan and systematic blind
spots. A count above 16 triggers permanent direct execution. The cutoff
is a heuristic for this workload, not an optimality guarantee.

## R872 | Equal sample budgets

For each circular start, change 4 or 64 consecutive positions out of
175. Expected routes follow R869: patch at four, direct at 64. These
are density labels, not retrospective fastest-arm labels.

|16-position sample|First errors / 175 low|First errors / 175 high|Cluster mixture µs|
|---|---:|---:|---:|
|Prefix|15|100|593.8|
|Even spacing|0|0|491.3|
|Rotate contiguous window|15|100|597.2|

Spacing **PASS** for the census. Gaps are 10 or 11 positions, so four
adjacent edits touch at most one sample and 64 touch at least five.
Switching requires three. Prefix rotation eventually catches every
stationary high cluster but also falsely abandons some low panels.
Spacing saved 17.27% [13.46,20.80] vs prefix, **UNCERTAIN** against
15%. The archived census includes explicit missed 64-position sets.

## R873 | Exclude every static sample position

Draw edits from the 159 unsampled positions each revision. Moving
the spaced sample forward one position per revision saved 36.04%
[32.33,40.51] at 64 such edits (683 vs 1,067 µs). Its overhead was
1.39% [−2.42,6.20] on the ordinary equal mixture of clustered and
uniform panels at both densities. **PASS** on both criteria. Direct
took 639 µs under high exclusion. A moving set of exclusions could
still defeat this schedule. The scan knows the density class exactly
but can duplicate the work of finding changed positions.

## R874 | Reuse comparison work

On the first revision, save at most 16 changes while counting before
the first answer. If there are more, use adjacency from the beginning.
Otherwise compile, answer, then apply the saved changes. On subsequent
revisions, update the private bank during the scan. Upon seeing a
17th change, discard that bank and use direct answers from that graph
onward. No partial version is returned to callers.

|Ordinary mixture, fresh inputs|Mean panel µs|
|---|---:|
|Direct|600.7|
|Separate count then patch|543.2|
|Moving spaced sample|544.4|
|Integrated|490.1|

**PASS.** Integrated saved 9.77% [6.80,13.25] vs separate count
(target 5%) and 9.97% [2.73,18.27] vs moving spacing (noninferiority
margin 10%). Thirty additional checks exercised 16 and 17 changes at
each possible revision, including late partial-bank abandonment.
These checks concern correctness. Timing panels are stationary. Next
test switching back after long high-to-low transitions, including
recompilation, without assuming the first two lists arrive together.

## Reproduction and scope

Runners b7571055, 9b556fb2, a8dc8533. Linux AMD EPYC 9V74, CPU 2,
uncontrolled clock, CPython 3.12.14, integer output masks and float64
posterior, NumPy 2.3.5 analysis. Synthetic panels use 16 graphs and
one R868 posterior acquisition per timed run. All selectors can see
the first revision before output. Training generation, fitting and
stream assembly are outside timing. Fixed schedules are precomputed.
No real language, teacher, memory or general routing verdict.

Each study has 64 seed blocks. Compare mean panel medians within
study, using 10,000 paired block resamples (95% R872, 97.5% otherwise).
Do not compare absolute timings across studies. R871 replay and all
three compressed summary replays matched. Independent checks reconstruct
posterior decisions, adjacency outputs, route changes and order balance.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for n in 872 873 874; do
  D=$(mktemp -d)
  taskset -c 2 python scripts/r$n.py "$D"
  python scripts/check_r$n.py "$D"
done
~~~

For audit only copy runs.jsonl.gz into a fresh directory per study and
execute its checker with assertions enabled. Seeds and cases reconstruct
inputs. Trials contain ns, number of bank uses and output masks.
Offline ns cover generation and fit. Time columns follow runner arms,
ranges are minimum, median and maximum of panel medians.
