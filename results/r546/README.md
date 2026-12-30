# R546 · The learned order only breaks classical ties

**PASS for finite equivalence.** [Plan](../../research/R546.md)
ef49b645 · [code](../../scripts/r546.py) 0f4b872a · [keys](keys.json)
· [summary](report.json)

Enumerating winner partitions and binary answer assignments for
one to seven voters gave 127202 states and 94 distinct canonical
count keys. Renaming winner IDs in first-occurrence order covers
every equality pattern. Counts alone determine action scores.
The 2210 ordered key comparisons at equal voter counts include
some pairs that cannot co-occur, making this a sufficient check.

For all three frozen R545 models, the learned score strictly
respects different sums of plurality counts. Within each sum,
replace learned scores by their ascending ordinal ranks. The
maximum rank is six. Thus comparing 16 times the sum plus the
rank preserves every pairwise ordering, including ties. In the
enumerated non-unanimous states no positive preference for asking
over skipping appeared at equal classical gain. This explains
why the live request frequency stayed fixed. It does not imply
identical choices among different questions or generalize to
other trained weights. No new statistical test was performed.

Each .tie file holds one unsigned byte in keys.json order. Key
addressing is charged separately in R547. The deployed system
also needs the shared graph representation and executor.

    OPENBLAS_NUM_THREADS=1 python scripts/r546.py /tmp/new546
    OPENBLAS_NUM_THREADS=1 python scripts/check_r545.py results/r545 results/r546

All archived decisions replayed from integer scores. R545
documents key definitions, dependencies and test samples.
