# R256 | Full refresh restores coverage but barely changes the student

**H06 FAIL** on the registered [fixed-answer replay](../../research/R256.md).
Exact uniform length-70 accuracy gained 0.024 pp versus the required
0.5 pp. Keep the original pool for these traces. Both passes reproduced
the same non-timing rows.

|Pool and tie rule|Target retained /60|Exact /60|Accuracy|Mean processing ms|
|---|---:|---:|---:|---:|
|Frozen 1024, historical|43|34|97.412%|4.888|
|Refresh, historical|51|34|97.436%|15.437|
|Refresh, catalogue only|52|34|97.436%|8.074|

The full scan ranked all 3,705,306 minimal five-state binary automata using
the same 52 observations. With historical ties, every target reached
rank 137 or better. Of 11 missing from the initial 1024, eight now reached
the retained 16. Six of those tied for minimum loss, two trailed by one.
None was selected. Only task 24902149 changed its output, gaining 1.435 pp
without recovering the exact target. Changing the tie rule as well changed
ten outputs and exchanged one exact recovery for another.

Post hoc gold selection of the best retained table per task would score
98.703% before refresh and 99.313% after. This diagnostic uses the hidden
target. Coverage matters, but these answers and the current compiler
realized little of its potential. Next isolate acquisition timing by
refreshing at 48 answers before asking the last four, using the same
final full scan, noise and question budget for both arms.

|Seed|Tasks|Refresh minus frozen pp [paired 95%]|
|---|---:|---:|
|24901|22|0 [0,0]|
|24902|21|0.068 [0,0.205]|
|24903|17|0 [0,0]|

Two resampling intervals collapse because every observed difference
is zero. The FAIL rule applies to this reused panel. These intervals
cannot rule out rare effects on new tasks. No new H1–3 decision.

## Reproduce

Run `bash scripts/replay_r256.sh /tmp/new-r256`. See meta.json for CPU
and versions. Single thread, uncontrolled clocks, g++ -O3 AVX2 and POPCNT,
byte states and integer losses. Historical priority sorts by losses at
52, 48, 40 then catalogue ID. Fresh SIMD top-1024 tails strictly exceeded
the 16th loss throughout. Independent scalar traversal of every valid mask
confirmed both full rankings through rank 16 and measured target ranks.
The checker shares the catalogue, not the SIMD scoring. All 180 shortlists
passed Python checks of loss, order and exact product counts. Frozen
artifacts matched R255. Bootstrap uses 10,000 draws per block.

Costs start with stored observations and, for frozen, the existing pool.
They include scoring, ordering, packing and compilation. They exclude
initial acquisition, catalogue setup, verification and deployment.
Historical refresh reconstructs earlier losses in Python. The difference
from catalogue-only timing includes that implementation cost. Raw files
include both runs, with per-task times in ns and one-based target ranks.
