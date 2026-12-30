# R282 first cohort · invalid for inference

The acquisition replay passed all 768 routes. Native fitting and
deployment ran. Before scoring, scripts/check_r187.py stopped on its
historical topology exclusion assertion. The empty replay.json records
the interrupted verification. [Matched keys](overlap.json) reproduce
via `python scripts/r282_overlap.py results/r282`. Ten topologies had
already appeared in R176, R178, R179 or R183. None matched R181
training. This is a partition failure, not evidence that the recurrence
trained on these examples. Do not pool these runs with the retry.

[Protocol](../../research/R282.md) · acquisition and fitting bc508c3 ·
deployment and verification 68dae78 · [retry plan](../../research/R282_retry.md).
The prior R228 exclusion function did not include those four cohorts.
The retry adds all R187 checker exclusions and this entire first cohort.
