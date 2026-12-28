# R398 · Scaling recovers some lost accuracy

[Registration](../../research/R398.md) · [Fits and preprocessing](meta.json)
· [Raw](tasks.jsonl.gz) · [Independent replay](audit.jsonl.gz) · [Intervals](summary.json)

Run `bash scripts/replay_r398.sh /tmp/new-r398` with a full checkout.
Collection 3611fb0. Same 1920 training and 384 synthetic evaluation
logs as R397. Evaluation reuses R395. All arms retain the current
task's nine length weights and 55 bank marginals. M omits the raw
block. J adds 511 signed reply coordinates. E multiplies these by
0.5015524105880069. U and V replace the raw block with the preceding
task's replies, wrapping within each split, scaled and unscaled
respectively. R397 U instead shifted marginals. No test fitting.

The dimensionless multiplier is the square root of the ratio of
total squared marginal entries to total squared signed entries over
training tasks. The denominator is 1920 × 48 because each task has
48 distinct unit-magnitude replies. This matches RMS block norms
across tasks, without matching individual coordinates or gradients.

|Input|Exact /384 by seed|Edge %|Word %|Build ms|Serve ms|
|---|---|---:|---:|---:|---:|
|M marginal|353, 352, 350|97.19|98.99|323.6|170.4|
|J joint|326, 327, 329|96.83|97.57|328.4|172.9|
|E scaled joint|341, 344, 345|97.00|98.56|325.8|171.4|
|U scaled shifted|350, 348, 347|97.08|98.84|324.9|168.9|
|V shifted|336, 337, 340|96.90|98.03|327.4|172.7|

## Decisions

Central 98.4% paired intervals average three fits per task first.
The 384 tasks share 24 calibration cohorts. Intervals condition on
the fixed cyclic shift, which creates dependence across boundaries.

* E minus J +4.17 pp [2.52, 5.90], UNCERTAIN at +3 pp.
* E minus M −2.17 pp [−3.30, −1.13], FAIL at −1 pp.
* E minus U −1.30 pp [−2.52, −0.09], FAIL at +1 pp.

E recovered 15, 17 and 16 exact outcomes from J without losses.
Against M it gained none and lost 12, 8 and 5. This accounts for
48 of the original 73 lost fit-task outcomes. The remainder is
inconsistent with the registered one-point tolerance. Even shifted
answers performed better on average. This single shift does not
establish a general benefit of unrelated inputs. Query identity
and noisy answer signs are coupled. Next hold the 48 question IDs
fixed and separately ablate signs versus a presence-only channel.
Keep M for this decoder and R395 as classical control. No historical,
teacher-speed or independent generalization claim.

## Checks and costs

All six M/J parameter sets matched R397 exactly. The checker
recomputed the training scale via exhaustive candidate votes within
1e-12, reconstructed all generated tables and checked 17280 trial
label vectors, reachability, minimality and product equivalence.
All 15 fits hit the 40-epoch cap with convergence warnings. Each
NPZ stores W,V,b,c for the same 575–64–55 float64 MLP (323512 bytes).
Adam batch 64, seeds 39701–3. Linux Xeon Platinum 8573C CPU 0,
2300 MHz snapshot uncontrolled, GCC 14.2 -O3 helper, Python 3.12.14,
NumPy 2.3.5, sklearn 1.8.0, one thread. Archive read 0.800 s,
scale fit 1.366 s, per-arm feature prep 1.387–1.611 s and mean
training 1.205–1.464 s per model. Timings sum task medians over
three shuffled repeats and average fits. Batch one. Construction
includes features and decoding. Serving uses only the 11-byte DFA
on 128 length-70 words. Excludes historical acquisition, imports,
serialization, scoring and audit. Peak RAM and energy unmeasured.
