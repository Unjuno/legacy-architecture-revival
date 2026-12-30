# R499 · Robustness by changing only the prefix lottery

**PASS** on the [registered interval](../../research/R499.md) 3a42a068.
[Fit](../../scripts/r499.py) 1f6fd615, [integer checker](../../scripts/check_r499.py)
ab5e8fd2, [packed census](audit.json), [bounds](band.json).
The lottery uses 19 of R495's 21 existing trees. Keep R495's private
sampling rule and replace only the [weights and active list](mix.json).
At 5% independent noise, correct adoption decreases by 1.352 percentage
points from R495. In exchange the guarantees now cover every marginal
reversal probability from 5.0% through 5.1% for both specified models.

|Channel|Correct per attempt at 5%|At 5.1%|Wrong among installed at 5.1%|
|---|---:|---:|---:|
|Independent|60.779%|60.391%|0.99359%|
|Minimum correct assignment|60.702%|60.260%|0.36115%|
|Maximum violation assignment|64.748%|64.386%|0.99600%|

The last row maximizes 99 times wrong minus correct per attempt.
Its error rate need not maximize the conditional ratio. Every paired
assignment meets the cap because its linear violation is nonpositive
at both endpoints and affine between them. Changing the paired mass
preserves the ordering of assignments for each linear criterion.
The independent envelope uses the lower endpoint weight for each
nonclean correct mask and the upper for each nonclean wrong mask,
reversing endpoints for the clean mask. The tie bit has no effect,
verified by comparing count rows. Thus correct adoption is at least
60.259% across both families and installed error at most 1%.
Integers in band.json give unnormalized slacks for five times correct
minus three times total and correct minus 99 times wrong.

This is a conditional census on uniform synthetic orders with private
choices independent of the channel. It does not cover arbitrary
correlations, natural text or changing noise in response to probes.
No teacher speed or generalization conclusion. Reuse the R496 host
and dependencies. A single fit took 3.185 s wall and packed replay
54.181 s including Python startup, concurrent with R497. These omit
prior library construction and final bound checking. Floating solver
choices may vary. To check archived weights independently, copy only
mix.json to a fresh directory and run the last two commands there.

    time OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python scripts/r499.py /tmp/new499
    time python -S scripts/check_r495.py /tmp/new499
    python -S scripts/check_r499.py /tmp/new499
