# R339 · Learned priorities add little to adaptive voting

[Protocol](../../research/R339.md) · [Raw](tasks.jsonl) · [Host and fits](meta.json)
· [Intervals](summary.json) · [Vote diagnostics](splits.json)

Run `bash scripts/replay_r339.sh /tmp/new-r339` with R338 and its
exclusion dependencies. Three fresh synthetic blocks 33901–3 of
256, excluding 50317 canonical graphs. Each fit uses its matching
4096 R327 training graphs and masks. Rebuild the first 36 noisy
answers (signed sparse input) and predict all 511 clean answers
with 32 ReLU units and sigmoid outputs. Ten Adam epochs, batch 128.
All fits reached the cap. NPZ files contain both weight matrices
then both bias vectors, 132988 parameter bytes per fit.

One forward pass ranks unseen questions by distance from 0.5.
R commits to 12 shuffled questions and L to 12 learned priorities.
D maximizes weighted disagreement after every answer. H uses
learned priorities only among equally good D splits. Shared initial
scan, positional 5% flips, 48 distinct questions and stable minimum
loss over the same 1024 machines. Fixed policies score selected
paths directly. Adaptive policies use R336 lazy voting. No neural
calls after construction. Deployment uses the same 11-byte DFA.

Policy | Exact /768 | Word % | Warm ms | Charged ms | Single use ms
---|---:|---:|---:|---:|---:
R random | 409 | 93.13 | 3.977 | 4.738 | 198.90
L learned | 442 | 93.82 | 4.120 | 15.196 | 2839.36
D adaptive | 666 | 98.29 | 4.360 | 5.122 | 199.28
H learned ties | 667 | 98.31 | 4.534 | 15.609 | 2839.78

H10 local UNCERTAIN. L gained 85 and lost 52 against R. All
three 99% paired intervals crossed zero. H06 local UNCERTAIN.
H changed 765 traces versus D but gained nine exact solutions
and lost eight. H09 local FAIL. Every charged H/D time ratio
lower bound exceeded 2.85. Even without setup H had higher
mean cost. There is no measured amortization crossover with D.

Post hoc, mean minority share of the weighted vote on the first
chosen question was 8.09% for R, 12.79% for L and 37.13% for
both D and H. Over all twelve decisions it averaged 17.46% for
D and 17.51% for H. Later decisions involve different histories.
The initial tie constraint guarantees equal first split quality
for H and D. A changed trace alone says little about recovery.
Prefer D here. Next test whether learned priorities help under
a parallel observation constraint where adaptive round trips
are costly, against a classical nonadaptive diversity control.

One pinned CPU, unmanaged clock, GCC -O3 AVX2, float32 MLP and
integer selection. One shuffled batch-one measurement per path.
Raw ns. Warm includes observations, scan, ranking, selection,
validation and 128 length-70 predictions. Charge setup per 256
tasks or once for single use. L/H also pay R327 data generation
(including original trace creation), preparation and fitting.
No compilation, logging, weight export, evaluation, power or peak
RAM measurements. Independent full-bank checks verified 3072
traces and products and 393216 predictions. No H1–3 conclusions.
