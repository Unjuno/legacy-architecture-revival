# R485 · One more comparison closes the gap for uniform pair noise

[Protocol](../../research/R485.md) 7c8056d2 · [Host](meta.json)
8ccbd7c8 · [Full grid](summary.json) cd5353f1 · [Independent checks](../../scripts/check_r485.py)
347a78e2 · [Selected policy](l1m1.json)

**Existence PASS** for the synthetic uniform target prior. Preserve
the R481 nine strict questions, add one strict comparison and retain
the final tie check. Twelve of 16 priced designs pass. Select l1m1,
the first feasible design maximizing minimum correct adoption. Each
cell gives correct per attempt / wrong among installations in percent.

|Policy|Independent 5%|25% uniform pairs|27.5% uniform pairs|
|---|---:|---:|---:|
|Ignore extra reply|63.025 / 0.972|75.455 / 1.824|73.000 / 2.068|
|Require confirmation|59.874 / 0.469|75.000 / 0.802|72.500 / 0.911|
|Selective correction|60.530 / 0.482|75.095 / 0.801|72.604 / 0.910|

Pure confirmation needs ten clean strict replies, giving 0.95^10
correct probability. Correction recovers ten more one-flip cases
among 480 target and strict slot combinations. Holding everything
uncertain would miss the 60% gate. R484's bound concerns ten total
questions. Here the eleventh question changes the paired channel
to 55 possible pairs. The ignore arm controls for this change.
The 27.5% mixture preserves 5% per slot. Adjacent stress (25%
cyclic pairs) gave 75% correct and zero wrong for l1m1. Independent
10% stress failed at 35.675% correct and 2.748% conditional error.

Per-target risk still matters. Before coordinate balancing, 38 of
48 targets miss 60% correct under independent errors and 20 exceed
1% conditional error under each uniform pair law. [R486](../r486/README.md)
checks the balancing wrapper and a harder paired law.

## Method

For each prefix choose one of 13 probes, then an action (hold or
one of 48 orders) on each reply. At a leaf, d mismatches with a
proposed order give independent likelihood 19^(10−d)/20^10. For
matched pairs the likelihood is 145/200 at d=0, 1/200 at d=1 or
2, zero otherwise. A single strict mismatch pairs with the guard.
Aggregate correct and wrong mass over uniform orders. Maximize
C + λ(C − 99E) + μ(B − 99W) for independent masses C,E and
matched pair masses B,W. Prefix contributions separate. Filenames
encode λ and 20μ. The grid is a feasibility search. Selection and
scoring use the same exact probability models. No out-of-sample
semantic inference or global optimality claim.

## Reproduction

```sh
OPENBLAS_NUM_THREADS=1 python scripts/r485.py /tmp/new485
python -S scripts/report_r485.py /tmp/new485
python -S scripts/check_r485.py /tmp/new485
python -S scripts/check_r476.py results/r481/policy.json
```

CPython 3.12.14, NumPy 2.3.5 integer scoring, one Xeon Platinum
8573C core 0, reported 2300 MHz unmanaged. Building and validating
all 18 alternatives took 340 ms once excluding input and disk output.
Replay uses Python integers and a standard-library interpreter at
depth ten. Depth nine remains the default. No speed, RAM or H2 gate.
Each gzip contains one byte per R471 target then eleven-bit mask
(low bit first), 0 holds, otherwise order ID plus one. Summary counts
index laws in table order then adjacent and independent 10%, target,
and correct/wrong/held. Full replay covers 98304 cells per arm.
Independent leaf reconstruction matched every output and all three
primary counts. Exact census with no sampling interval.
