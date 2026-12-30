# R353 · Better questions helped search but missed direct generation

[Registration](../../research/R353.md) · [Traces, models and moves](tasks.jsonl)
· [Host](meta.json) · [Contrasts and costs](summary.json) ·
[Exact length-70 diagnostics](diagnosis.json)

Run `bash scripts/replay_r353.sh /tmp/new-r353` from repository root
with R181 fits, training arrays, R352 archives, AVX2/POPCNT Linux,
GCC/G++, Python, NumPy, SciPy and scikit-learn. Original collection
revision 8defae8. All 768 synthetic H64 tasks are reused. The 128
length-70 evaluation words per task are fresh. In this channel,
replies flip at 1% through length six and 9% for longer queries.

R350 replayed R352's L (disagreement only) and C (count-guided)
question choices. All methods receive the same 48 answers per path.
The common supplier retrieves 1024 machines for question selection.
B chooses one by R352's count-weighted error. A emits a legal table
using one R181 MLP pass. U searches from four random graphs. G
substitutes A's graph for the first. K starts from four distinct
graphs ranked by unweighted error in the bank. All searches use
eight rounds of 164 evaluations with acceptance refitting. U, G
and K have equal proposal counts, not equal total cost. Every route
deploys an 11-byte table without a downstream generator.

Method | L exact | C exact | L word % | C word % | C local ms | C charged ms
---|---:|---:|---:|---:|---:|---:
B bank | 642 | 709 | 97.45 | 99.12 | 8.48 | 9.25
A direct | 0 | 0 | 62.71 | 61.80 | 8.77 | 40.44
U random search | 242 | 280 | 85.25 | 86.14 | 26.97 | 27.73
G assisted search | 296 | 356 | 86.72 | 88.62 | 27.28 | 58.95
K bank-start search | 638 | 702 | 97.22 | 98.79 | 29.29 | 30.06

## Paired results

H06 word accuracy, C minus L in percentage points, central 99.2%
intervals resampling whole calibration cohorts within seed:

* B **PASS** +1.67 [1.03, 2.43], gaining 75 exact recoveries and losing eight.
* A **FAIL** −0.91 [−2.11, 0.27]. The upper bound misses +0.5.
  A harmful effect remains uncertain.
* G **PASS** +1.91 [0.61, 3.27]. Equivalent machines appeared in
  374 searches versus 337. Exact gains and losses were 143 and 83.
* K **PASS** +1.56 [0.82, 2.42]. Coverage rose from 726 to 749,
  but B still selected seven more exact languages on C.

H10 **PASS** against random starts on C, +9.90 exact points
[5.08, 14.71]. G gained 134 and lost 58. H08 **FAIL** for direct
versus B on C, −92.32 points [−94.53, −89.84]. Prefer B when
already paying for this acquisition policy. U is a weak comparator
for a generator that has access to such a supplier.

## Where the direct output fails

Post hoc, R251 product-state counts over all binary inputs of length
70 give C accuracies 99.17% for B and 61.90% for A. Holding each A
graph fixed, assign each terminal state its most frequent true label
under those exact counts. Even this privileged choice reaches only
73.87% (74.13% on L). This is a ceiling for those graphs and that
uniform input distribution. It is not an attainable deployment score.

No A graph matched the canonical target under either supplier.
Both use breadth-first numbering and each five-state target is
minimal. An equivalent five-state DFA must be isomorphic to that
target, so changing accepting states alone cannot repair any A
language. A also missed 17.68 of 48 observed replies on C on average.
The R181 model trained on passive observations with different noise.
This experiment cannot separate training mismatch from limitations
of independent slots. Next retrain the same decoder on matching
adaptive logs, compare to passive training at equal task counts,
and test on fresh graphs before changing the output architecture.

## Cost boundary

One pinned Xeon core, unmanaged clock, batch one, GCC -O3 integer
acquisition, NumPy float32 generator inputs, Python scalar execution.
One shuffled measurement per path. Raw ns. Local includes shared
prefix and bank, acquisition, consumer build, checks and 128 predictions.
Only B pays its native final selection. Charged adds index setup per
256, historical R352 calibration per 16 and R181 data, fit and load
per 256 where applicable. Single-task totals and timing ranges are
in the summary. Excludes source compilation, imports, fixtures,
archive output and research replay. Backend and historical cost
differences remain. No energy, peak RAM, real semantic or H1–3 claim.

Verification reproduced 1536 slot decodes, 4608 searches, 7680
language products and 983040 labels. No canonical test graph was
in the R181 training arrays.
