# R551 · More posterior samples help but one answer is insufficient

**PASS for both limitations tested.** [Plan](../../research/R551.md)
c45ae5a6 · [code](../../scripts/r551.py) f5f9bc19 · [raw](runs.jsonl)
· [summary](report.json) · [host](meta.json)

|Decision policy|Held-out correct %|
|---|---:|
|First seven orders|19.09|
|Moment-selected seven from 28|20.82|
|All 28|29.16|
|All 256|36.60|
|All 256, no question|27.36|

For R550's 24-field, eight-chain distribution, increasing from
moment-selected seven to 256 gained 15.78 pp (12.97–18.59).
Even the optimal one-comparison population mean is bounded above
by **40.44%** with the registered simultaneous confidence level.
Small tables and insufficient information both matter.

Condition on the observed chains, signs and group. The best action
is a question and two predicted winners, or a single fixed winner.
For each fixed action its empirical mean over 256 hidden orders
is unbiased. Maximizing over actions on those orders gives an
optimistic estimate in expectation. Scoring the selected action on
256 independent orders gives a feasible estimate. The two means
are 38.03% and 36.60%. Together their intervals bracket the true
optimum between 34.15% and 40.44% with at least 95% confidence.
The bound includes group-aware question selection. It applies to
this prior and comparison vocabulary, not other sources of knowledge.

    OPENBLAS_NUM_THREADS=1 python scripts/r551.py /tmp/new551
    OPENBLAS_NUM_THREADS=1 python scripts/check_r551.py results/r551

R550 dependencies. Each of 1024 independent cases uses 512
interleavings drawn by permuting repeated labels and mapping each
label occurrence to its next field. Integer scores and binary64
summaries, one pinned thread. Each action stores one-based question
(zero skips), forward and reverse candidate indices, construction
hits and evaluation hits. Candidate indices and retained order
indices are zero-based. Independent survivor and histogram replay
verified all 524288 winners and 5120 actions. See R533 for the
empirical Bernstein reference. The case, not the simulated order,
is the unit. The secondary interval is separate. Wall seconds
measure analysis only.
