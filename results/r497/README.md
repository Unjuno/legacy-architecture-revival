# R497 · Selective hold remains unresolved

**UNCERTAIN.** [Protocol](../../research/R497.md) 7249c75f,
[search](../../scripts/r497.py) 17c4f3f1, [solver output](search.json).
No incumbent within 180 solver seconds, so no packed replay.
The 2534 integer variables include both tree and leaf choices,
plus 22 separate continuous potentials. R496's infeasibility report
cannot transfer to this larger search. Equal payoff signatures are
interchangeable only for these uniform targets and noise criteria.

The first invocation at edb5cacb failed input validation before
optimization because the constraint width omitted leaf variables.
The corrected run took 181.617 s including setup, overlapping R499.
Same host and versions as R496. Three process threads observed.
No inference about deployment latency.

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python scripts/r497.py /tmp/new497

If another solver run exports mix.json, verify with
`python -S scripts/check_r495.py /tmp/new497`. Next compare realized
lottery execution costs with a deterministic control on common inputs.
