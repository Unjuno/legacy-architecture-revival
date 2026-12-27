# R327 · Conditioning the table generator on earlier edges

[Registration](../../research/R327.md) · [First attempt](../r327/README.md)
· [Tasks](tasks.jsonl) · [Fit curves and environment](meta.json)
· [Analysis](summary.json)

Run `bash scripts/replay_r327.sh /tmp/fresh-r327` with R324 records
and R152 panel. Synthetic replay of R324 positions 64–511 per seed,
disjoint from R326 but previously studied. Each training NPZ stores
the signed observation vectors, canonical edges and masks. Refit
from seeds 32701–3. Each fit has its own training graphs. All arms
use the R326 F question distribution with position-coupled noise.

I and P use 10 five-output heads plus a shared five-bit acceptance
head, each with 561 inputs and 32 ReLU units. The 50 prefix inputs
are zero in I. P sees true previous one-hot edges during training,
then its own decisions during deployment. Both constrain legal
discovery order as in R181. Each takes one greedy path with no
search. O scores individual decisions given true previous edges,
including the true grammar state. Its decisions need not jointly
form a legal machine. C rescores the archived R324 tier.

One pinned CPU, unmanaged clock, float32 inputs, scikit-learn Adam
batch 128, batch one construction. Raw ns. Local times cover 48
answers, decoding, format checks and 128 scalar predictions.
Charged means add training data and relevant fits once per 448
tasks, including the shared acceptance head in each standalone
cost. Exclude imports, archive I/O, fixtures, audits and scoring.
C quality only. No energy or memory estimate. No teacher speed claim.

## Findings on 1344 paired targets

Decoder | Correct edges % | Correct graphs | Word % | Equivalent | Local ms | Charged ms
---|---:|---:|---:|---:|---:|---:
I | 38.51 | 0 | 60.12 | 0 | 1.085 | 10.763
P | 34.16 | 0 | 59.84 | 0 | 1.073 | 10.518
C | 81.99 | 757 | 93.61 | 743 | — | —
O diagnostic | 45.13 | 0 | — | — | — | —

H10 local FAIL. P minus I edge accuracy fell 4.35 points. Paired
99% intervals by block were [−6.43,−2.99], [−6.29,−2.97] and
[−5.38,−1.94] points. H08 local FAIL. P trailed C by 33.77 word
points. All three upper bounds were below −30 points.

Replacing the generated history with true history fixed 1987
decisions and broke 513. Even with that information, no task had
all ten decisions right. Propagation matters, yet removing it alone
does not recover a graph. O changes both classifier input and legal
choices. Next separate those effects by scoring true-prefix logits
under the original generated legality mask, holding the trajectory
fixed. Neither the pilot nor the oracle establishes an intrinsic
limit on autoregression. All 63 fits issued convergence warnings
at the registered ten-epoch cap. No training extension was applied.

The first audit assumed both signs must occur in each log. One
32703 training row had 48 negatives. Retain it. Replaced that
assumption with a signed-domain check and independently reconstructed
all 589824 training answers. The audit also verified disjoint
topologies, 4032 product comparisons and 516096 predictions. The
first training NPZ matched the aborted run byte for byte.
