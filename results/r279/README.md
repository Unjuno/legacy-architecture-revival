# R279 · Functional supervision recovers losses but misses the classical gate

**Supervision PASS, H06 versus compiled voting FAIL.** On 1536 new
synthetic tasks, switching the target from coordinate agreement to
uniform length-70 accuracy with the full features gained 0.322 pp
[0.166, 0.490]. It improved 53 tasks and hurt 8. Against R250
compiled voting the functional model gained on 5 and lost on 8,
a difference of −0.042 pp [−0.103, 0.002]. The interval excludes
the required +0.1 pp. It does not establish a strictly negative effect.

|Candidate choice|Accuracy %|Exact /1536|Mean build ms|
|---|---:|---:|---:|
|First minimum|99.668|1462|17.774|
|Gap only, coordinate|99.668|1462|17.979|
|Gap only, functional|99.668|1462|17.879|
|Gap and disagreement, coordinate|99.338|1382|19.613|
|Gap and disagreement, functional|99.660|1462|19.841|
|R250 compiled vote|99.702|1463|18.111|
|R277 direct generator|58.125|0|17.917|

Both gap-only fits returned first minimum on every task. With disagreement,
coordinate training changed 96 selections and chose above-minimum loss
84 times. Functional training changed 17 and never left the minima.
It recovered much of the loss introduced by coordinate ranking, without
improving on first minimum in aggregate. Even ideal selection among
16 could add only 0.185 pp over compilation here. Keep first minimum
as the inexpensive default. Next test whether reallocating observations
earlier offers more headroom than ranking an already resolved shortlist.
H1–3 NOT_RUN. No implication for historical failure causes.

## Costs and reproducibility

[Protocol d3fe21c](../../research/R279.md) · [raw](runs.jsonl) ·
[ranker weights and fit times](fit.json) · [summary](summary.json) ·
[host](meta.json). Runner 5db3187. Use assertions and a fresh directory.

```bash
bash scripts/replay_r279.sh /tmp/new-r279
cmp results/r277/weights.npy /tmp/new-r279/weights.npy
```

Append --classical to the shell command alone for a fit-free run.
Training uses 3072 R273 and R276 tasks, 49152 candidates. The five
fit.json ns entries cover input and bookkeeping, features, coordinate
labels, functional labels, and final assembly and solves. Joint fit
took 36.14 s, including 25.23 s for exact functional labels, about
23.53 ms per task amortized over this cohort for all four fits together.
Original training acquisition is extra. Summary fit_ms (1938 ms)
is the separate R277 generator fit, whose weights matched byte for byte.
Build means exclude fitting and include 17.742 ms common acquisition
with initialization amortized across the cohort. Full functional ranking
added 2.099 ms versus 0.032 ms for first minimum. No observed build
saving to offset training. One pinned CPU, uncontrolled clock, batch
one, FP64 NumPy and GCC -O3 AVX2 POPCNT integer acquisition. Compilation
first, other arms rotated. Host contention, including concurrent analysis,
and maxima above 600 ms limit timing interpretation. Logging, source
compilation and independent checks excluded. All outputs use 11 bytes.
Serving latency, peak RAM and energy unmeasured.

Independent scalar traversal and packed-bit disagreements reproduced
all selections without numerical tie discrepancies. Backward recursion
matched 1152 forward product counts sampled every 64th task across
training and evaluation. Uniform binary words of length 70 are counted
exactly. Intervals use 20000 paired task draws within three seeds,
central 97.5% per contrast, conditional on one fit. R278 summary
reproduced byte for byte after sharing the analysis code.
