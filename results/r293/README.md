# R293 · Partial consistency recovers much of the missing coverage

**H02 PASS, H06 PASS on coverage, H10 UNCERTAIN.** Prefer the existing
catalogue when available. On these fresh synthetic tasks, even the
better beam missed 195 target topologies and lost another 59 after
selection. Switching its prior from empirical to learned fixed 30
languages and broke seven, a net +5.99 pp. None of the three paired
99% lower limits reached +5 pp.

|Method|Targets present|Exact /384|Word %|Mean local ms|
|---|---:|---:|---:|---:|
|E independent empirical|2|2|75.99|8.61|
|L independent learned|9|7|77.34|8.71|
|B empirical beam|153|107|85.03|28.13|
|A learned beam|189|130|86.80|28.30|
|C catalogue consensus|unmeasured|180|90.91|6.12|

B versus E gained 105 exact with no losses. A versus L gained 181
covered targets and lost one. This measures a search intervention,
including extra work, ordering and diversity. The upstream gain in
coverage does not establish an advantage for a learned prior. All
proposal methods use the same 30-mask final solver (suffix J in JSON).
Next compare a stronger classical prefix score with the learned prior
at matched expansion counts. In particular, two unresolved paths that
reach the same missing edge with the same suffix must agree in every
completion. Their conflicting labels can contribute to the bound.

## Accounting and replay

Run `bash scripts/replay_r293.sh /tmp/new293` in the R291 environment.
[Registration](../../research/R293.md) and meta.json specify seeds,
revision and host. Single pinned CPU, uncontrolled clock, batch one.
Float32 MLP, float64 log scores, int16 counts. For a resolved state
with positive and negative counts, predicting either label costs at
least the smaller count. Summing over states gives a lower bound in
errors, ignoring unresolved words. Beam pruning remains heuristic.

Each beam produced 1020 unique rows plus four repeats. Mean partial
expansions through depth nine were 3666.0 B and 3655.4 A. Raw pools
are hex rows of ten BFS edges plus one byte (unused for joint scoring).
Summary costs are mean, minimum, median and maximum ms including
acquisition through checked selection. Setup ns separate in meta.json,
R181 data and fit times excluded. Catalogue initialization alone took
890 ms. C uses native search with a different budget. Timings do not
identify intrinsic efficiency or total deployed cost. No energy, peak,
deployment, H1–3 or semantic evaluation in this cycle.

Independent direct scoring verified 1572864 rows and 1536 selections.
Scalar beam replay matched both beams on the first task of each fit.
