# R380 · How much does question selection depend on seeing the target?

[Registration](../../research/R380.md) · [Raw interventions](tasks.jsonl.gz)
· [Worker runs](meta.json) · [Decisions](summary.json) · [Sensitivity](sensitivity.json)

Run `bash scripts/replay_r380.sh /tmp/new-r380` with a full checkout,
R379 archive and R379 dependencies. Collection 27daea8, Xeon 8573C
CPU 0, 2300 MHz snapshot, uncontrolled clock, one BLAS/OpenMP thread.
Python/NumPy integer pair coverage, GCC 14.2 -O3 standalone R367.
No injected waits or deployment timing comparison.

## Diagnostic intervention

Reuse all 384 synthetic R379 graphs, seeds 37901–3. Keep the first
36 observations, calibration, shuffled tie priorities, position-based
noise draws and 128 length-70 test strings. Edit only the retrieved
1024-table shortlist before selecting two batches of six questions.
Rank remaining tables by disagreement then bytes, taking 64 each time.
Raw indices refer to the R379 pool in stored order. The exact solver
receives only the 48 weighted observations and can construct the target
in every arm. T is copied from R379. C was recomputed and matched.

|Arm and deletion|Deleted rows|Changed question traces vs C|Exact by seed|Total /384|Word %|
|---|---:|---:|---|---:|---:|
|C none|0|0|108,109,99|316|98.069|
|X target table|375|328|105,107,99|311|98.120|
|R random other graph row|375|26|108,109,99|316|98.061|
|G all rows with target transitions|899|346|104,108,98|310|98.073|
|K matched random other graph rows|899|62|108,109,99|316|98.061|
|P random non-target from initial 64|375|295|107,109,99|315|98.179|
|T training retrieval|—|—|81,78,83|242|95.559|

Nine banks lacked the target graph. Deletions were matched at zero
there. The graph comparison ignores acceptance masks and uses the
canonical breadth-first numbering with fixed input alphabet. R and K
use the same shuffle prefix. P checks sensitivity to removing a row
that actually participates. P−X was +1.04 points descriptively.

## Local H06 results

Registered central 98.4% paired intervals, 10000 cohort draws within
seeds. Differences in exact recovery percentage points.

|Contrast|Estimate [interval]|Minimum|Decision|
|---|---|---:|---|
|R−X loss from removing the target|1.30 [−2.34,4.95]|5|FAIL|
|K−G loss from removing its graph|1.56 [−1.82,4.95]|5|FAIL|
|G−T retained catalogue advantage|17.71 [13.28,21.88]|5|PASS|

The two FAIL decisions reject the registered large-loss predictions.
Both intervals include zero. They do not establish equivalence.
G rescued 83 and lost 15 versus T. The gap survives removal of
the target graph from the question selector. It could still reflect
catalogue scale, close structural neighbors or the original retrieval
boundary. This reused-data, gold-dependent intervention cannot establish
performance on an unseen family or justify deployment of the deletion
rule. Keep the R379 weighted reference for practical use.

Post hoc, the upper endpoints of the first two intervals were only
one task below the first count reaching 5 points (20/384). As a
Monte Carlo check, convolve the eight observed cohort totals per seed
eight times with replacement, then combine seeds. Integer counts sum
to 8^24 ordered draws. Exact conditional inverse-CDF upper endpoints
are 4.95 and 4.69 points. The lower endpoint for G−T is 13.54.
All decisions persist. This check does not reduce task sampling
error or account for new removal shuffles.

Independently reconstructed removals and 4608 selected sets, checked
168 sampled global optima, 2688 language products and 344064 labels.
Next vary catalogue density without consulting gold, using nested
subsets fixed before drawing new tasks. No teacher or H1–H3 decision.
