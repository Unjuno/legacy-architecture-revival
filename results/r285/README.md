# R285 · Independent replication at 43 answers

**H2 UNCERTAIN.** The 2.029× R284 point estimate did not replicate.
Across 2304 new tasks, speedup was 1.744× (runs 1.804× and 1.681×).
All three blocks passed teacher gain over direct, transfer within
1 pp, payload and peak. All three intervals crossed both the 95%
teacher floor and the 2× speed threshold for their respective tests.
H1/H3 NOT_RUN.

|Route|Accuracy %|Mean µs / 64|Mean bytes|Median peak KiB range|
|---|---:|---:|---:|---:|
|Scalar teacher|95.301|8.799|99.09|728–732|
|Grouped teacher|95.301|5.454|99.09|728–732|
|First minimum|94.420|3.096|11|660|
|Compiled|95.095|3.127|11|660|

|Block|Teacher % [98.75%]|Compiled minus teacher pp [98.75%]|Time ratio [98.75%]|
|---|---|---|---|
|38601|95.15 [94.31,95.95]|−0.094 [−0.301,0.111]|0.599 [0.493,0.728]|
|38602|95.34 [94.49,96.11]|−0.364 [−0.628,−0.114]|0.578 [0.483,0.690]|
|38603|95.41 [94.59,96.21]|−0.159 [−0.385,0.064]|0.546 [0.449,0.667]|

Compilation changed 436 tables, gaining 0.675 pp over first minimum
but only one additional exact target (1490 versus 1489). The two
tables use identical code. Prefer direct selection when its quality
suffices. Consider compilation for frequent reuse at a tolerated
0.206 pp mean loss relative to voting. A hard 95% quality requirement
is not established here.

## Costs and mixture

Initial acquisition took 3.452 ms and three adaptive probes 0.176 ms
on average, including simulated responses. Packing cost 0.134 ms and
compilation 1.599 ms. With setup divided across 2304 tasks, the full
build averaged 5.696 ms. Subtracting compilation gives an estimated
4.098 ms teacher build. The 2.327 µs mean saving per 64-word batch
recovers compilation at about 688 whole batches. At 10000 batches,
projected totals are 36.96 versus 58.63 ms. This assumes stationary
reuse and equal shared costs, excluding external answer collection,
loading, research checks, source compilation, logging and energy.

Only 659 tasks required voting. In that group the teacher scored
90.83% and the compiled table 90.11% at 3.40× speedup. The other
1645 used a common table at 97.09%. In a post hoc sensitivity analysis
let p in [0,1] be the voting fraction. Hold each group's mean teacher
accuracy and mean grouped teacher and student times fixed. Weight
each pair of means by 1−p and p. Solving for ≥95% teacher accuracy
requires p ≤ 33.41%, while teacher time ≥ twice student time requires
p ≥ 39.29%. The overlap margin of −5.88 pp has a descriptive paired
95% interval [−15.52,2.92] (10000 within-block draws, seed 285).
This does not prove incompatibility. Changing the acquisition policy
can change both conditional means. Next test improved question choice
at fixed count against the same teacher implementation. Changing
only the mix is not supported by these estimates.

## Reproduce

Run `bash scripts/replay_r285.sh /tmp/new-r285` with assertions enabled.
[Protocol 6e4aabc](../../research/R285.md) · [host](meta.json) ·
[inputs](inputs.jsonl) · [gates](summary.json) · [cost](cost.json) ·
[mixture](mix.json). Runner 373b8f1. New seeds 28501–3 × 768, excluding
R282 retry and its predecessors under the registered split. Fixed
40 initial plus three adaptive answers with 5% noise, stable shortlist,
R250 compilation and strict majority shortcut. R284 compatibility
passed on all 768 archived prefixes. Vectorized word expansion verified
all new adaptive choices, cumulative losses and rankings with the
shared initial scanner. Scalar replay checked test labels. Native
tests passed 5616 vote and 26 rejection cases. R284 at 43 and R285
gate summaries reproduced byte for byte.

One pinned CPU, uncontrolled clock, GCC -O3 integer serving, AVX2
POPCNT acquisition. Two runs with four rotations of 16 resident calls
per task per route, ASCII through labels, 64 fresh length-70 words
per task. Six isolated VmHWM readings per block and arm with 768
models. Paired task bootstrap with 10000 draws per block. The faster
teacher was grouped in every block. Timing uncertainty excludes host
and backend changes.
