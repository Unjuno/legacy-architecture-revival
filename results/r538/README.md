# R538 · Native live winners

**Quality PASS, speed FAIL.** [Plan](../../research/R538.md)
a5ff5b01 · [fixture](../../scripts/fixture_r538.py) c64ae851 ·
[runner](../../scripts/r538.py) 30be2482 · [host](meta.json) ·
[tasks](tasks.jsonl) · [blocks](blocks.jsonl) · [summary](report.json)

32537 of 32768 emitted bytes matched the hidden-order winner.
Accuracy 99.295%, approximate 95% interval 99.191–99.399% using
4096 independent task means. This reproduces R537 quality on new
requests and sampled orders. Graphs are reused. Every task needed
two stored replies and 37.927% of requests asked a live question.
Simulated answers are local bit reads. External delay is excluded.

|Filtering|Median ns/request|Requests/s at median|Peak KiB|
|---|---:|---:|---:|
|Per order|645.33|1,549,595|5084|
|Shared prefixes|686.68|1,456,291|5084|

Median paired direct/shared time 0.975× (ranks 6–16, 0.893–0.994).
Shared filtering caches the survivors at each visited depth and
resumes at the common prefix of adjacent lexicographic orders.
The saved work did not offset overhead on this CPU. Both count
forward answers and totals per winning index using 16-bit lanes.
At most 648 orders are possible on this panel. Reverse counts
come from subtraction. Return the first plurality winner if a
question cannot improve expected accuracy. Otherwise ask the first
maximizer and return the first winner for the received answer.

Packed state averages 277.10 bytes per acquired task (eight signed
field bytes and two answer-mask bytes per surviving order). This
excludes container overhead, inputs, oracle and offline graphs.
State preparation used R537 trees. Compiling the 512 graph tables
took 602 ms total. Python branch selection and packing took median
18.64 µs per task. R539 measures full native acquisition separately.
No attention, neural inference or live API calls. No teacher gate.

## Archive and replay

[Expected](expected.bin) is a stream of unsigned byte triples
(question code zero for skip or one-based missing pair, predicted
byte, hidden-order gold). [Direct](direct.bin) and [shared](shared.bin)
are first-block output pairs without gold. All warmups matched the
independent Python reference. Timed checksums sum 256 times the
question code plus the winner. Task IDs index R509 and hidden IDs
index sorted extensions. For each shuffled paired block each
process performs four passes of eight requests per task after
warmup. Batch one, one pinned thread, GCC AVX-512BW/VL, integer
arithmetic. Clock sampled, uncontrolled. Peak uses process VmHWM
including resident fixtures. Jobs contain elapsed ns, KiB and sum.
Arrays give min, ranks 6, 11, 16 and max. Timing intervals assume
independent blocks and reflect this host.

    bash scripts/build_r538.sh /tmp/b538
    OPENBLAS_NUM_THREADS=1 python scripts/fixture_r538.py /tmp/new538 /tmp/new538.input
    OPENBLAS_NUM_THREADS=1 python scripts/r538.py /tmp/new538 /tmp/new538.input /tmp/b538
    OPENBLAS_NUM_THREADS=1 python scripts/check_r538.py

Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0.
The last command audits both published runs. Independent permutation
and tuple replay verified all gold labels. The R539 refactor also
replayed both R538 executables byte for byte.
