# R438 · First eligible input avoids unused directories

[Registration](../../research/R438.md) 6bb4675 · Collection cda47cf
· [Host](meta.json) · [Raw](runs.jsonl) · [Results](summary.json)

**Primary H09 local allocation and 5% overhead test PASS. Speed
advantage over repeat monitoring FAIL.** L and D constructed the
same schedules with identical solve counts. L allocated no directory
in six of 16 cells per seed (all four bypass lengths and the first
two delayed prefixes). When allocated, both request 11505 uint16
indices and 11505 uninitialized 158-byte policy rows, 1840800 bytes
of heap payload. This is neither measured RSS nor a reduction in
worst-case capacity.

|Seed|D immediate ms|L first eligible ms|R first repeat ms|L change vs D|
|---|---:|---:|---:|---:|
|43701|595.01|604.36|597.52|+1.57%|
|43702|579.11|586.95|582.90|+1.35%|
|43703|631.02|604.29|604.25|−4.24%|

L started on request 1 for broad and stress streams, 513 for
delayed streams and never for bypass. R waited until 581–632 on
delayed streams. At 10000 delayed inputs L saved 39–73 DP solves
vs R. R uses exact schedules before activation and quantized
schedules afterward. Timing comparisons with R are not equal-output
comparisons. Against D, L saves no solves by construction.

## Reproduction

Run `bash scripts/replay_r438.sh /tmp/new-r438` with R437 dependencies.
Reuse R437 NPZ references, append a stream of the first 512 bypass
requests and the first 9488 broad requests. No final length or
future requests available to the selector. Each C++ specialization
uses the same directory layout. Only R tracks previous keys.
At a noncacheable key L emits D's output without allocating.
R retains R437 semantics. The shared Python reconstruction checks
activation points, solve counts and draw identity. Each collection
compared 2635200 timed outputs bytewise against archived references.

Raw rows give seed, group (broad, stress, bypass, delayed), pass,
length, arm, wall ns, first allocation request (zero if none) and
solves. Sum medians across 16 cells per seed. Five shuffled passes,
nested lengths 32, 512, 4096 and 10000, fresh state, warm allocator.
Single Xeon 8573C core 0, uncontrolled 2300 MHz snapshot, GCC 14.2
-O3 -mavx2, double DP. Scalar request timing includes initialization,
monitoring, allocation, construction, copy, validation and release.
Shared buffers, audits, downstream execution, energy and peak memory
excluded. Descriptive ranges for three coupled blocks only. No
H1/H2/H3 decision.

The [repeat](repeat_summary.json) also passed the overhead test
and failed the 5% gain test. L's savings vs R ranged from −2.87%
to 4.66%. Use L if bypass-only traffic makes unused allocation
important. These results give little reason to tune the trigger
further. Next compare this learning-free baseline with direct
learned schedule generation under continuous inputs, including
offline creation and measured execution.
