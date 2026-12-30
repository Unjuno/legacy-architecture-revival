# R382 · Packing endpoints without dropping graphs

[Registration and preflight](../../research/R382.md) · [Workers](meta.json)
· [Raw timings](tasks.jsonl.gz) · [Endpoint checks](audit.json)
· [Paired decisions](summary.json)

Run `bash scripts/replay_r382.sh /tmp/new-r382` with the full checkout
and [R381 archive](../r381/README.md). Collection 935af77. Linux,
2300 MHz snapshot, uncontrolled frequency, pinned CPU, one thread,
GCC -O3 AVX2/POPCNT. Three new randomized complete timing repeats
per R381 seed. Each of 36 isolated processes constructs the full
index and handles one block of 128 synthetic five-state tasks.

## Representation

All 160675 canonical transition graphs and their valid acceptance
masks remain. Each endpoint is an integer from 0 to 4. For two
adjacent columns with values x and y, store x + 16y in one byte.
Recover x by masking with 15 and y by shifting right four bits.
AVX2 uses 16-bit shifts followed by per-byte masking to discard
bits from the neighboring byte. An odd final column pairs with zero.
No uncompressed endpoint index is built before packing.

F and P cache the R314 panel of 24 direct columns. N and D use the
R315 no-panel variant with on-demand composition. F and N use one
byte per endpoint. P and D use the new paired layout. Logical
135 or 111 columns become 68 or 56 physical columns. Graph records,
validity masks and lookup map retain their original representation.

The replay regenerates R381 inputs from archived targets, including
the same noise draws, calibration and 128 length-70 tests. Every
worker result is compared in memory against R381 F before storing
timings. The archived F records supply the shared outputs. This is
a representation test on existing tasks, with no new accuracy sample.
The 11-byte deployed DFA stays unchanged.

## Accounting

VmHWM includes native index construction, retrieval, simulated
answers, selection, unrestricted R367 search, prediction and output
buffers. It excludes the Python controller. Index capacity includes
vector capacities and direct map. Native time sums task medians plus
one median index setup per seed. Tasks include answer simulation,
selection, retrieval, reconstruction and execution, with no injected
wait. Exclude fixture generation, offline calibration, process startup,
compilation, audit and transport outside setup. Worker wall times are
separate. One clock environment and three repeats limit generality.

## Results

|Layout|Index bytes|Peak KiB range|Retrieval s|Native total s|
|---|---:|---:|---:|---:|
|F byte with panel|24,276,524|26,272–26,696|0.737|7.938|
|N byte on demand|20,418,092|22,504–22,924|0.850|7.825|
|P packed with panel|13,505,068|15,748–16,176|0.662|7.649|
|D packed on demand|11,575,852|13,864–14,292|0.892|8.109|

Stage sums use separate task medians and need not sum to the total.
Retrieval includes the initial simulated replies. Primary P versus F:

- Equivalence PASS. All 4608 task runs matched the archived ordered
  1024-row shortlists, traces, tables, costs, labels and exactness.
  Each layout also matched scalar traversal on 82104925 endpoints
  (160675 graphs × 511 binary words of length zero through eight).
  R381 full quality is therefore retained at 352/384 equivalent
  languages and 99.209% word accuracy.
- Peak memory PASS. All nine paired process savings were between
  39.40% and 40.06%, above the 30% threshold.
- Time PASS. P/F was 0.964 [0.936,0.991] against a 1.10 ceiling,
  central 95% paired interval from 10000 within-seed cohort draws.
  This interval conditions on measured setup and does not account
  for cross-machine or between-session variability. Replicate totals
  are in summary.json.

Prefer P for this benchmark. D has the smallest index but its on-demand
composition costs more retrieval time. Unlike R381 graph thinning, D
even uses fewer index bytes than the half catalogue while preserving
all graphs. This comparison concerns construction memory. The R367
search still took 6.311 s for P, much more than lookup. Test a verified
incumbent from the retrieved bank to tighten the search bound without
changing optimality or canonical tie order. No teacher comparison,
energy or general H1–H3 decision.
