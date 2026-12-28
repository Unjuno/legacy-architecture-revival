# R399 · Is the extra question mask harmful?

[Registration](../../research/R399.md) · [Fits](meta.json) · [Raw](tasks.jsonl.gz)
· [Audit](audit.jsonl.gz) · [Intervals](summary.json)

Run `bash scripts/replay_r399.sh /tmp/new-r399` with a full checkout.
Collection 6450ac3. Same synthetic R398 split (1920 training logs,
384 R395 replay tasks), same 0.5015524105880069 training-only scale.
All arms keep the task's 55 bank marginals and nine length weights.
The marginals already reflect the actual answers. This intervention
changes only the extra 511 coordinates.

|Auxiliary input|Exact /384 by seed|Edge %|Word %|Build ms|Serve ms|
|---|---|---:|---:|---:|---:|
|M none|353, 352, 350|97.19|98.99|283.2|146.2|
|P question presence|351, 351, 351|97.18|98.83|286.6|146.3|
|E signed replies|341, 344, 345|97.00|98.56|289.5|147.0|
|T permuted replies|349, 348, 348|97.14|98.81|307.1|149.6|
|Z previous question presence|350, 351, 352|97.20|98.87|288.1|146.2|

P assigns positive values to the 48 queried coordinates. Z rotates
the masks within each split. T keeps question IDs and permutes signs
within four stages (24, 12, 6, 6). This changed 3916, 1818, 900 and
924 signs respectively out of 18432 total evaluation replies.
T's timing includes permutation. P, E and T have equal auxiliary norms.

## Paired decisions

Central 98.4% intervals average the three fits within each task
before resampling 16-task cohorts within each evaluation seed.

* P minus M −0.17 pp [−0.955, +0.608], PASS at −1 pp.
* P minus E +2.00 pp [+0.955, +3.125], UNCERTAIN at +1 pp.
* E minus T −1.30 pp [−2.604, approximately 0], FAIL at +1 pp.

The first two bounds are close to their margins. Question presence
alone did not reproduce the full R398 degradation. Correctly aligned
auxiliary answers did not demonstrate the expected gain over shuffled
answers. This does not justify corrupting observations. The fixed
training budget, shifts in feature means, repeated evaluation panel
and dependence on retrieved evidence limit attribution. P and Z
tie in aggregate. Prefer M for decoder studies and R395 for construction.
Next test whether signed auxiliary inputs increase the training versus
held-out accuracy gap at fixed checkpoints on fresh graphs.

## Verification and timing

Independent verification regenerated the training scale, checked
permutation counts and support, and matched six R398 M/E parameter
sets exactly. It checked reachability, minimality, product equivalence
and all 17280 trial label vectors. Nonminimal outputs remain scored.
All 15 fits reached the 40-epoch cap with convergence warnings.
Seeds 39701–3, 575–64–55 float64 MLP (323512 bytes), NPZ order W,V,b,c,
Adam batch 64. Linux Xeon Platinum 8573C CPU 0, uncontrolled 2300 MHz
snapshot, GCC 14.2 -O3 helper, Python 3.12.14, NumPy 2.3.5, sklearn
1.8.0, one thread. Archive read 0.826 s, scale 1.489 s, feature prep
1.376–1.680 s per arm, mean fits 1.199–1.314 s per model. Times sum
task medians over three interleaved repeats and average seeds. Batch
one. Build includes features and decoding. Serve uses only the 11-byte
DFA on 128 length-70 words. Prior acquisition, imports, serialization,
scoring and audit excluded. Peak RAM, energy and teacher speed unmeasured.
