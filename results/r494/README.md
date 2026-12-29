# R494 · Full assignment pricing

[Protocol](../../research/R494.md) 3a145356 · [Code](../../scripts/r494.py)
0fb40af3 · [Audit](audit.json) · [Host](meta.json)

**UNCERTAIN.** Iteration 27 of 31 gives a certified upper bound of
62.399% (rounded up) on independent correct adoption under the joint
constraints. Aggregate prices repeated. This narrows R493's bound by
5.11 percentage points but leaves the 60% target open. The policy
maximizing this priced objective violates both risk requirements.

|Replay law|Correct per attempt|Wrong among installed|
|---|---:|---:|
|Independent 5%|72.513%|1.023%|
|Assignment maximizing 99E − C|75.208%|4.749%|
|Assignment minimizing C|72.500%|1.136%|

Definitions, finite scope, compiler, hardware and independent checks
follow [R493](../r493/README.md). The assignment maximizes a linear
violation. Conditional risk may peak elsewhere. Floating optimization
only suggests prices. The integer audit verifies the resulting bound.
Search took 86.63 s once, excluding compilation, imports, final writes
and verification. Use R493's two build commands and archived results.

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python scripts/r494.py /tmp/new494 /tmp/r493 four
    python -S scripts/check_r489.py /tmp/new494 6 /tmp/check493

Next test mixtures of the proposed continuation trees separately at
each prefix. A failed search over that subset cannot rule out other trees.
