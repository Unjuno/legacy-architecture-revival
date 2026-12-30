# R547 · Exact score extraction falls short on full cost

**FAIL for twofold speed.** [Plan](../../research/R547.md)
3aad4b63 · [runner](../../scripts/r547.py) c20ebf95 · [host](meta.json)
· [blocks](blocks.jsonl) · [summary](report.json)

|Final question policy|Packed bytes|Peak KiB|Median ns per eight requests plus acquisition|
|---|---:|---:|---:|
|Classical|145140|4048|2406|
|Dense learned scores|161524|4068|2719|
|Live MLP|145528|4052|3168|
|Ordinal extraction|145362|4052|2510|

Paired live/ordinal median 1.204 (1.135–1.386). Classical/ordinal
0.964 (0.869–1.043). The 388-byte neural scorer becomes 222 bytes,
but only 166 bytes are saved across the complete model. Shared
filtering and response handling remain. No advantage over simply
keeping classical ties was established. This is a component-level
H2 test with a small supervised scorer, not a strong teacher test.

Each .ord file is 128 offset bytes then the 94 ranks from R546.
For canonical key (n,s,a,b), index the offsets at 16n + 4s + a
then add b−1 to locate the rank. The native startup test verified
all 94 keys in both orientations for each fit. Each timed job
first passed complete R545 byte replay, then timed checksums.
Host metadata includes file reading and packing from extracted
ranks only. Exhaustive extraction time was not measured.

    bash scripts/build_r545.sh /tmp/b547 ordinal
    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
    python scripts/train_r545.py /tmp/fresh545 /tmp/input547
    python scripts/r547.py /tmp/new547 /tmp/input547 /tmp/b547

Uses the archived R545 networks and R546 ranks. The training
command recreates the input fixture. Same hardware conventions,
test tasks, units and interval ranks as [R545](../r545/README.md).
Next isolate whether a learned model can replace the order
enumeration itself under the same answer budget.
