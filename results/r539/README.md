# R539 · Full native acquisition and service

**FAIL for 2× at one use.** [Plan](../../research/R539.md)
8fbcb0f9 · [code](../../scripts/r539.cpp) 8f496693 · [host](meta.json)
· [blocks](blocks.jsonl) · [summary](report.json)

|Requests per acquisition|Scan ns|Partition ns|Paired time ratio (ranks 6–16)|
|---:|---:|---:|---:|
|1|974|669|1.449 (1.293–1.629)|
|8|5277|4966|1.054 (0.996–1.110)|

Each time is per task, including two stored-question lookups,
answer-conditioned state selection, all live posterior work and
winner emission in memory. The first request uses the first group
of each R538 task. Every process first replayed all eight groups
against the R538 byte reference. The 99.295% result covers the
whole fixture. No independent quality retest. Costs exclude
obtaining graph IDs, initial observations, compilation, fitting,
file I/O and external response delay.

The scan copies every compatible record to a scratch array.
Stable partition computes four contiguous ranges per graph once.
Two answers now select a view into the relevant range. Serialized
graph rows and question IDs need 507910 bytes. Five 16-bit offsets
per graph add 5120 bytes to the partition representation. Both
binaries reserve the offset fields and scratch. All median process
peaks were 4408 KiB, so RSS does not establish equal payload size.
The one-use partition build cost was median 247846 ns for all 512
graphs after loading. Dividing by the difference of one-use medians
gives a rough break-even of 814 acquisitions across the panel,
conditional on this mix and no updates. The eight-use interval
includes parity, so no reliable break-even there.

R538 timing conventions. Job suffix is request count. Raw jobs
append setup ns and common packed bytes to the R538 triplet.
Scan setup measures the empty timer. A next experiment should
compare a cheap group-aware last-question policy with full
enumeration under the same observations and response budget.

    bash scripts/build_r539.sh /tmp/b539
    OPENBLAS_NUM_THREADS=1 python scripts/r539.py /tmp/new539 /tmp/b539
    OPENBLAS_NUM_THREADS=1 python scripts/check_r538.py
