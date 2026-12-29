# R552 · Four arbitrary binary answers are insufficient

**PASS for the four-bit limitation.** [Plan](../../research/R552.md)
4176c61e · [corrected code](../../scripts/r552.py) b5aa1ae8 ·
[raw](runs.jsonl) · [summary](report.json) · [host](meta.json)

|Bits|Held-out mass %|Optimistic mass %|Upper confidence endpoint %|
|---:|---:|---:|---:|
|0|26.36|26.54|29.34|
|1|40.80|41.11|43.97|
|2|58.40|58.93|61.66|
|3|76.91|77.79|80.17|
|4|92.21|93.26|95.12|
|5|99.09|99.82|100.00|

At least five bits are necessary to attain 99% mean winner accuracy
on this synthetic population. Five-bit sufficiency is UNCERTAIN.
The feasible five-bit lower endpoint is 97.61%. More importantly,
that policy allows arbitrary questions, including direct encoding
of the winner. It is not a feasible comparison-only policy.
The one-bit upper endpoint can exceed R551 because the oracle is
stronger. No claim about a real semantic model follows.

For a fixed group, k binary replies produce at most 2^k transcripts
even with adaptive choices. Each transcript yields one prediction.
The chance of a hit cannot exceed the total probability of the
2^k most likely winners. Randomizing cannot improve this bound.
An unrestricted oracle could return a code identifying a winner
in this set, mapping others to a default code. Estimate the mass
of a feasible set by choosing it on the first 512 orders and
scoring on the other 512. The maximum empirical mass on all 1024
orders is optimistic by the R551 argument. Apply R533 empirical
Bernstein bounds over 1024 IID cases with 24 tails, clipping
displayed probability endpoints to [0,1]. Each raw case stores
both 64-bin vote histograms. One CPU, integer counts and binary64
means. Offline diagnostics only.

    OPENBLAS_NUM_THREADS=1 python scripts/r552.py /tmp/new552
    OPENBLAS_NUM_THREADS=1 python scripts/check_r552.py results/r552
    OPENBLAS_NUM_THREADS=1 python scripts/check_r551.py results/r551

The [invalid first run](../r552-invalid/README.md) used half the
required draws and is excluded. The corrected run kept the same
protocol and seeds, checked both sample sizes and replayed 1048576
winners with independent bit masks. All twelve intervals matched.
R551 passed replay after the sampler change. Next compare a
practical adaptive pair-selection policy against this relaxed
bound while charging for every reply.
