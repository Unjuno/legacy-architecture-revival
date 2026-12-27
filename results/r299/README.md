# R299 · Compression preserved quality but failed the speed gate

**H2 FAIL** on the 48-answer R298 catalogue acquisition. H1/H3
NOT_RUN. Retain the majority-shortcut vote when quality matters.
Compilation saved payload and retained word accuracy within one point
in every block, but did not double throughput. The teacher gain over
direct selection was uncertain in block three.

|Route|Accuracy on 24576 fresh words|Mean bytes|Mean µs per 64|
|---|---:|---:|---:|
|Direct first minimum|97.852%|11|3.542|
|Weighted teacher, grouped|98.275%|45.43|3.772|
|Compiled|98.161%|11|3.961|

Teacher and student median native process peaks were 644 and 632–634
KiB respectively. Across blocks the compiled / faster teacher time
ratio lower limits were 0.546, 0.713 and 0.704, all above 0.5.
The primary pooled speedup was 0.950× and a separate [repeat](../r299_repeat/summary.json)
gave 0.994× with identical models and predictions. No savings repay
the mean 592 µs compilation cost under these observed pooled rates.

## Why the vote is a weak compression target

The first table has a strict majority of total weight on 342/384
tasks. The teacher already runs that single table. Only 42 tasks
require voting. On those the observed 2.882× speedup (repeat 2.356×)
came with accuracy falling from 95.76% to 94.72%. This subset is
descriptive and does not establish H2. Do not drop the other tasks.

Holding all teacher times fixed, even zero student time on voting
tasks yields at most total teacher time divided by student time on
collapsed tasks, 1.029× (repeat 1.115×). The identical single-table
kernels have noisy timings. Substituting the corresponding teacher
times on collapsed tasks gives 1.382× (repeat 1.346×). These are
conditional diagnostics for optimizing voting alone. Faster execution
of the common kernel would also benefit the teacher.

Of the 64 direct misses, 29 targets were absent, 20 had strictly
more disagreements and 15 tied. The top-16 cap retained 353 of 355
available targets. Compilation changed 21 tables, fixing two exact
outcomes and breaking two. Both single-table routes recovered 320
languages. Next test whether a smaller observation budget improves
the tradeoff across the full population using the same optimized
teacher. Compare with the strong 48-answer direct baseline at equal
total cost, including the cost of obtaining answers.

## Audit and replay

Run `bash scripts/replay_r299.sh /tmp/new299` in the R298 environment.
[Registration](../../research/R299.md), meta.json and replay flags
specify the host and build. One pinned thread, uncontrolled clock,
uint8 states and integer votes. Each timing group repeats a resident
ASCII request 16 times. Input creation and acquisition are excluded.
Raw ns, summary µs, build_ms.build_ns in ms. Build includes offline
reconstruction of final losses from archived observations, packing
and compilation. See R298 for acquisition. No power measurement.

The first wrapper stopped after producing summary.json because the
audit script was missing. Its stale R285 postprocessing commands were
removed. The independent audit then reconstructed all 384 serialized
banks, students and labels from R298. A full rerun in r299_repeat
passed the same checks plus 5616 native vote and 26 rejection cases.
Both outputs are preserved. These are repeated measurements on the
same synthetic tasks. No new topology or semantic confirmation.
