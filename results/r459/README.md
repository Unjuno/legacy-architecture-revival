# R459 · A fused training-time selector on fresh mixed requests

[Registration](../../research/R459.md) 2333230 · [Collection](meta.json)
df03f78 · [Analysis](summary.json) 91e025c · [Trials](runs.jsonl)
**Selection speed PASS, local H1 transfer PASS on both measures,
H09 full cost UNCERTAIN on both.** Median of per-unit medians fell
from 25.52 to 6.21 ms for selection (4.11× ratio). This speedup
applies only to offline selection. Both paths certified all
1920000 answers. No deployment speedup inferred.

|Per 80000 requests unless noted|Mean|99% interval|Positive units|
|---|---:|---:|---:|
|Reference minus twice fused selection, ms per fit|14.24|12.60 to 16.34|24/24|
|Expected equivalents saved|190.77|162.76 to 218.03|24/24|
|Observed equivalents saved|127.11|47.87 to 205.83|19/24|
|Expected full savings, ms|0.80|−0.81 to 2.34|18/24|
|Observed full savings, ms|−1.75|−5.02 to 1.47|10/24|

At 40 µs per equivalent, observed work saved 5.08 ms on average,
less than the selection median. Expected work saved 7.63 ms.
Neither total interval excludes zero. Keep A at this lifetime.
Next test one build over 320000 requests with fresh independent
fits and tapes to check whether greater reuse covers the selector.

After collection GCC warned about possible dangling references in
the initializer list for the input loop. Replaced it with three
explicit reads. Rebuilt with -Werror and checked byte equality
against all 80 archived U trees. Timings remain from df03f78.
· [Archived parity](parity.jsonl)

## Mechanism and checks

The selector receives a frozen R419 tree, 256 regional examples
and DP labels, and NumPy powers of early and late failure probabilities.
It routes training rows, scores the current rounded schedule and each
intact label on that leaf, then emits U with the first minimum.
The R431 operation order, double arithmetic and disabled contraction
help preserve rounding. Selection equality is empirical for these
trees. No guarantee for arbitrary support sizes or other runtimes.

All 56 archived U texts from R457 and R458 matched before fresh
collection. Compare the entire U tree with R457 on each new pass,
check native regional schedules against Python routing and scoring,
verify unchanged high-rate outputs, replay traces and certify
terminal decisions. Both arms use identical deployed tree sizes.
The Python reference also produces diagnostic T and audit records,
while the fused version emits U alone. The speed contrast covers
the two implemented workflows and cannot isolate compiler effects.

## Replay and scope

Run `bash scripts/replay_r459.sh /tmp/new-r459` with R458 dependencies.
Verify saved results with `python scripts/check_r459.py results/r459`.
R458 archive schema. Linux Xeon 8573C core 0, uncontrolled 2300 MHz,
GCC 14.2 C++17 -O3 -mavx2 -ffp-contract=off, Python 3.12.14, NumPy
2.3.5, scikit-learn 1.8.0. Scalar requests, double rates, byte
actions, pipe blocks of 250. R455 B training PCG64 45901–24 and
R440 test seeds 45951–74. One new 80000-request stream per fit.
CART state 45550. Only the early-rate <=3% branch differs.

Both arms pay for the common compressed grid, labels, fitting,
conversion, restore, schedule construction, execution and release.
U pays the fused selection wall time including NumPy preparation,
subprocess, transfer and formatting. No reference audit, shared
query generation, deployment process launch or deployment pipes.
Service excludes external latency. Modeled full costs add 40000 ns
per equivalent (probes plus rounds times price index divided by ten).
Prices are hypothetical. No peak RAM, energy or teacher speed claim.

Per-unit timing differences are medians over three shuffled pairs.
Summary times in ns. Paired bootstrap over 24 independent units,
20000 PCG64 45999 resamples, 99% percentile intervals with family
target 95% over five contrasts. Fixed input law, hardware and tree
settings limit generalization.
