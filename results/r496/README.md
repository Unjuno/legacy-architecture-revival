# R496 · Deterministic splicing

**UNCERTAIN.** [Registration](../../research/R496.md) 02cb61b8,
[search](../../scripts/r496.py) 997ae6d6, [record](search.json).
HiGHS reported infeasibility for 602 integer choices plus 22 free
assignment potentials. No tree to replay. No independently checked
infeasibility certificate. In particular this does not imply that
randomness is necessary. The library only contains trees retained
by the R495 lottery. R497 relaxes the fixed adoption decisions.

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python scripts/r496.py /tmp/new496

One 6.798 s observation from library loading through solver return.
Xeon Platinum 8573C, reported 2300 MHz unmanaged, CPU affinity 0–4,
four CPU quota, solver threading automatic. Python 3.12.14, NumPy
2.3.5, SciPy 1.17.0, integer counts and float64 solver. No random
inputs, no hardware comparison. The full archived mixture is the
input. No new teacher calls or samples. Construction excludes the
upstream work to obtain the library.
