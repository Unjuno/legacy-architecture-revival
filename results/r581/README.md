# R581–582 · When to build a tree and whether to learn that choice

[Previous task](../r578/README.md), [horizon protocol](../../research/R581.md)
and [selection protocol](../../research/R582.md). R580 replay verified
69,120 transcripts before collection. Each study samples 256 fresh
eight-word groups on eight two-field chains in 16 streams. Earlier
group orbits excluded. Only local truthful comparisons at execution.

## R581 · Primary 90 uses UNCERTAIN

Times are cumulative from a cold build in ms. Typical times average
per-group medians of five randomized rounds. Mean retained tree
bytes are measured in a separate replay with R578 accounting. Scan
uses transitive closure within a decision and no persistent tree.

|Uses|Scan|Packed duel|Packed bytes|5% gate|
|---:|---:|---:|---:|---|
|1|0.053|0.077|3706|FAIL|
|8|0.240|0.366|16536|FAIL|
|16|0.452|0.628|26441|FAIL|
|32|0.885|1.042|40624|FAIL|
|64|1.749|1.716|60321|UNCERTAIN|
|90|2.451|2.192|72487|UNCERTAIN|
|128|3.495|2.829|86887|PASS|
|180|4.915|3.601|102772|PASS|

Paired seed t intervals use Bonferroni over eight horizons.
At 90 the 5% margin was 136 μs [−9, 281], so R580's positive
result is not independently confirmed at this stricter gate.
At 128 the margin was 491 μs [260, 723]. The first passing grid
point is not an exact crossover. Packed used fewer questions at
all checkpoints (11.08 vs 13.98 at 90). A delay on each reply
could change the time choice. Tree storage is not process RSS.

## R582 · FAIL for learned selection

[Raw results](../r582/report.json). The teacher signal is the
R581 median timing difference at 90 uses. Input features are
sorted total and even-position bit counts, distinct head patterns,
number of universally dominated words and total opposite minimal
difference pairs. Depth-three CART trees are exported as nested
feature index, threshold and two children, with method-name leaves.
The deployed decision uses one traversal, then the selected fixed
builder. No model inference library is required for that traversal.
This is generation of a selector within one problem family.

|Method|Typical online ms|Packed choices of 256|Questions per use|
|---|---:|---:|---:|
|Scan|2.613|0|14.021|
|Packed|2.214|256|10.959|
|Stump|2.234|189|11.555|
|Depth three, fit mean|2.220|194|11.456|

All three fits made identical choices. Treat them as dependent.
In fixed-arm median timings scan won on 82 groups. Switching
from packed to scan helped on 29 of the 62 switches, hurt on
33 and left 194 groups unchanged by construction. The corresponding
stump counts were 36, 31 and 189. This diagnostic ignores selection
overhead. Choosing the faster fixed median after seeing the test
outcomes gives 2.042 ms, an optimistic reference affected by noise.

The 6.543 s label charge sums both fixed arms' R581 timings up
to 90, excluding later uses, audit and file IO. Adding features,
fitting and export gives about 6.55 s per model. With 10,000
new groups, learned mean was 2.875 ms. The 5% margin against
fixed packed was −0.772 ms [−0.853, −0.690] and against scan
−0.393 ms [−0.493, −0.292]. Even at one million groups (2.227 ms)
or with all offline costs sunk (2.220 ms) the margin against
packed failed. There is no estimated payback versus packed at
these means. These results do not rule out adaptive selection
using observed prefix reuse. Next compare a fixed switch time
to an online rule using only past decision costs, including the
cost of building after the switch.

## Verification and reproduction

Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0, sklearn 1.8.0.
Pinned CPU, batch one group, no external waits or energy data.
See meta.json for versions, CPU snapshot, revision and exported
R582 models. Times in ns, ranges give minimum, median, maximum.
R581 uses shared prefixes, not independent samples across horizons.
R582 charges selection and building in every cold round. Five
repetitions are checked during timing. Its chosen outputs are
stored by reference to the fixed arm. Independent checks covered
92,160 R581 and 46,080 R582 source traces with closure proofs,
plus 1,024 held-out choices against refitted sklearn models.
R582 always trains from the archived R581 measurements. Repeating
R581 may yield different timings and different timing labels.

```sh
export OPENBLAS_NUM_THREADS=1
python scripts/r581.py /tmp/new581
python scripts/check_r581.py /tmp/new581
python scripts/r582.py /tmp/new582
python scripts/check_r582.py /tmp/new582
```
