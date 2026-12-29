# R524 · Mixed workloads erase the large kernel gain

**FAIL for 20% time reduction.** [Plan](../../research/R524.md)
5ec31e05 · [implementation](../../scripts/survivors_r524.hpp)
ad6ea398 · [measurements](blocks.jsonl) · [report](report.json) ·
[host](meta.json)

|Selector, eight uses|Vector tables ns|Survivor masks ns|Paired table / mask|
|---|---:|---:|---:|
|Vector binary32 MLP|1573|1572|0.990 (0.938–1.089)|
|R515 levels|1245|1261|0.942 (0.902–1.025)|
|R509 switch|832|1022|0.825 (0.744–0.933)|

R523's 64-candidate executor gains do not establish a speedup
across this workload. Here the rule is acquired each time, the
selector is included, the rule has eight fields, and sizes range
from 2 to 128. Masked loads use one chunk through 64 candidates.
At 128, compare two chunk winners in priority order. The alternative
builds R520 tables and uses scalar scoring below 16 candidates.
The primary binary32 median process peaks were 3092 and 3088 KiB.
All binned selector outputs, warmup rule and winner bytes and timed
sums passed. The different-quality switch is a secondary control.
See [R525](../r525/README.md) for size-specific timing.

Same R519 measurement protocol and job format with mode 0 for
vector tables and 1 for masks, 21 shuffled blocks 52401–52421.
Both use R521 vector binary32 and matching AVX-512F/BW flags. No
cross-study ratios. CPU 0 on Xeon 8573C, unmanaged 2300 MHz reported,
GCC 14.2, one acquisition per request. Synthetic observations only.

    bash scripts/build_r524.sh /tmp/b524
    python -S scripts/r524.py /tmp/new524 /tmp/b524
    python -S scripts/audit_r520.py 524
