# R468 · Matched cache intervention

[Protocol](../../research/R468.md) 2093641 · [Collection](meta.json)
06fbadd · [Raw](runs.jsonl) · [Audit and estimates](summary.json)
0a895f7 · [Earlier mixed comparison](../r467/README.md)

## Results

**Reversal PASS from F, UNCERTAIN from B.** Holding the stream
fixed, caching reverses the full-call comparison. Splitting calls
alone removes clear evidence for a D advantage. The incremental
benefit of caching still favors C over D relative to split calls.

|Contrast in ms per 65536 requests|Mean|Adjusted interval|Positive fits|
|---|---:|---:|---:|
|F, C minus D|46.33|30.36 to 63.05|22/24|
|B, C minus D|−3.83|−19.49 to 11.84|11/24|
|K, C minus D|−48.06|−64.03 to −33.77|0/24|
|F minus K advantage of D|96.00|88.99 to 104.97|24/24|
|B minus K advantage of D|43.99|38.20 to 49.87|24/24|

Last two rows take differences within repeats before medians.
C planning fell from 174.23 ms (F) to 126.57 (B) and 73.86 (K).
D took 12.34, 14.76 and 8.64 ms respectively. D pays 31.59 ms
to fit and incurs 83.39 ms more modeled observation cost in every
mode on average. Host planning savings cover these charges only
in the full-call mean. The K margin is about 0.11% of modeled
total. Prefer cached C on these recurring inputs. Do not attribute
the full reversal to avoiding repeated work alone. Batch size and
memory allocation can change host costs without changing widths.
A useful falsification is a fresh all-distinct replication with
split C, to see if R467's only positive gate survives this control.

All 384 blocks × three repeats × six arms reproduced the archived
widths and work and matched full-tape truth. The audit checked
trial order, work and cancellation of build and external charges
in the interactions. Reanalysis reproduced summary.json byte for
byte. Both R467 reference and boundary tests passed.

## Design and checks

C evaluates all 16 widths with the R467 survival matrices.
D predicts one width with its depth-eight CART. Both use the same
exact stopping loop. Replay only R467's recurring streams. Each
lifetime includes 16 blocks of 4096 requests. Half of each block
after the first reuses shuffled specifications with fresh replies.
All alternatives see identical requests, prices and independent
reply tapes per request. Each of three repeats starts with a fresh
fit and matrices. Charge the same build to each mode within a policy.

|Mode|Initial planning|Later planning|
|---|---|---|
|F|4096 rows|4096 rows|
|B|Two calls of 2048|Two calls of 2048|
|K|4096 and copy 2048 widths|Gather 2048 and score 2048|

Keys come from the caller at no charge. B tests sensitivity to
batch size. Its initial call differs from K as well. All six arms
are randomly ordered within each repeat and block. Timed stages
include routing, width construction, cache handling, execution
and answer validation. Generation of synthetic inputs, external
work accounting, archived checks and imports excluded. No cache
of answers. Raw triples record planning ns, execution ns and
observed probe equivalents. Build costs in ns appear in block zero.
Summary stages in ms are build, planning, execution and modeled
observation charges at 40 µs per equivalent. Stage means of medians
need not add to paired estimates. Use the median of three paired
contrasts per fit before averaging. Bootstrap the same 24 fit IDs
jointly 20000 times, PCG64 46899, central 99% intervals for five
contrasts targeting family 95%. Reused data, conditional inference.

## Replay

From repo root with R467 archives and versions in meta.json.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python scripts/r468.py /tmp/new468
python scripts/report_r468.py /tmp/new468
```

For analysis only copy runs.jsonl to an empty directory and run
the second command there. Linux Xeon Platinum 8573C core 0,
uncontrolled reported 2300 MHz, single thread, Python 3.12.14,
NumPy 2.3.5 float64, sklearn 1.8.0 float32 prediction inputs.
No physical external wait, memory, energy or H2 measurements.
