# R558–559 · What survives faster input processing?

See [prior task, encoding and costs](../r555/README.md),
[R558 protocol](../../research/R558.md) and [R559 protocol](../../research/R559.md).
Each run uses four fresh streams of 256 synthetic tasks. All
11,264 decisions passed independent winner and certificate checks.

## R558

Replace only mask construction. Broadcast unsigned shifts over
64 integers and pack equality with sign preferences little-endian
into one integer per field. Both paths visit 1,536 bits per task.
The packed path allocates dense temporaries. Every mask and every
ordered question matched across implementations. R558 uses a
gapped ordinal encoding preserving the R557 order and ties.

|Policy|Mean questions|Scalar mean μs|Packed mean μs|
|---|---:|---:|---:|
|Cached skip|21.683|368.77|150.83|
|Compiled first|19.155|601.01|369.10|

**PASS** for halving cached time. Half scalar minus packed mean
was 33.55 μs with 95% interval [24.50, 42.60]. The 2.44× gain
is a backend change. At the point estimates, paying an additional
constant (369.10 − 150.83) / (21.683 − 19.155) ≈ 86 μs per
serial reply equalizes packed costs. This is a model of waiting.
No evidence here for identical behavior on real or noisy queries.

## R559

[Raw summary](../r559/report.json). All arms packed. **FAIL**
for learned priorities even when training and compilation are
free. Mean online μs were 157.31 cached, 351.68 compiled first,
401.61 original first, 377.30 ratio, 392.14 learned (average of
three fixed R556 fits). The 5% margin was −58.05 μs with 95%
interval [−72.86, −43.24]. Over 10,000 uses, learned mean with
construction rises to 485.81 μs vs 351.71 compiled. Learned
also took 20.015 questions versus 19.486 for compiled, so no
nonnegative serial wait or reuse count favors it over compiled
at these means. The question counts limit the value of further
encoder tuning for this specific learned ordering. Next isolate
whether count-only features alias states requiring different
comparisons before investing in a larger generator.

## Reproduce

Same dependencies and report conventions as R555–557. Batch one,
one pinned CPU, one timing per task and arm, randomized order,
local truthful replies. Includes list conversion to arrays and
all proof work. Model fitting is offline. No attention or generator
in the query loop. RAM and energy unmeasured. No H2 or H3 test.
R557 archive replay passed after adding the optional encoder.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python scripts/r558.py /tmp/new558
python scripts/r558.py /tmp/new558 check
python scripts/r559.py /tmp/new559
python scripts/r559.py /tmp/new559 check
python scripts/r557.py results/r557 check
```
