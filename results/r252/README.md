# R252 | Four distinguishing answers recover all 36 available targets

**H06 UNCERTAIN** under [cef9ed7](../../research/R252.md). On the same
60 disputed R251 tasks, active questions improved uniform length-70
accuracy by 3.349 pp over random questions. Only one block established
the required 1 pp gain. Active improved 34 tasks, hurt seven and tied
19 versus uniform. This is one noise realization on reused structures.

|Policy|Compiled uniform %|Teacher sampled %|Compiled sampled %|Strict majority|Speed vs teacher|
|---|---:|---:|---:|---:|---:|
|Stop|94.127|94.183|94.194|0|3.297×|
|Uniform|93.759|94.115|93.896|6|2.497×|
|Active|97.108|96.994|97.100|45|1.459×|

|Seed|Tasks|Active minus uniform pp [paired 95%]|
|---|---:|---:|
|24901|22|7.497 [3.574,12.441]|
|24902|21|1.130 [−0.069,2.639]|
|24903|17|0.721 [−1.272,2.730]|

The post hoc [membership audit](membership.json) compares canonical
tables to the **original** 16 options before any new answer. Active
selected the exact target on all 36 tasks containing it, versus 14 for
stop and 12 for uniform. All residual errors came from the other 24.
Their uniform accuracy went from 92.659% to 92.769%. Two of these
tables were perfect at length 70 despite being structurally different.
The oracle used for attribution is unavailable during selection. This
small sample cannot establish universal recovery.

More evidence also accelerated the teacher. Active grouped voting took
4.777 µs per batch versus 3.274 µs for the compiled student. Mean
incremental Python update and compilation took 8.185 and 1.447 ms
respectively versus 0.363 and 5.519 ms for uniform. These components
exclude the shared R250 prefix, evaluation and validation. Equal label
budgets did not imply equal cost. No new population H1–3 decision.
Next hold these four answers fixed and rerank a broader original pool
before truncation. Compare target coverage, new errors on the 36 and
standalone rebuild cost without exposing target membership to the policy.

## Replay

Run `bash scripts/replay_r252.sh /tmp/new-r252`. Intel Xeon Platinum
8573C, uncontrolled clock, GCC 14.2 -O3, Python 3.12.14, NumPy 2.3.5,
one CPU thread. Exact integer updates, signed 64-bit deployment votes.
Uniform accuracy uses R251 product counts divided by 2^70. Deployment
reuses 1024 words per task, batches of 64, four rotations of 16 calls,
faster of word and grouped teacher by block. Each interval resamples
paired tasks 10000 times. The checker independently reconstructed 480
responses, 180 banks and 180 tables. Native labels matched scalar
execution. Repeat data reproduce all non-timing rows and give 1.460×
active speed. The R250 artifact checks and R251 exact count replay
also passed after extracting shared helpers.
