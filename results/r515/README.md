# R515 · Hardware population counts

**Functional PASS, resource FAIL.** [Protocol](../../research/R515.md)
10e328ae · [code](../../scripts/r514.py) 727c5169 · [raw](blocks.jsonl)
· [summary](report.json) · [environment](meta.json)

|Build|MLP ns|Shared levels ns|Switch ns|Paired MLP/levels|
|---|---:|---:|---:|---:|
|Two masked words|1393|680|331|2.074 (1.912–2.431)|
|Byte scan|1392|748|348|1.923 (1.762–2.064)|

Both builds enable POPCNT in every arm, with the same R513 bytes
and R514 parity checks. The primary build uses two 64-bit counts
to locate the level within a 16-row checkpoint block. Relative to
the same-flag byte scan this gained 1.069× (1.014–1.169). Comparisons
to R514 also change compiler flags and collection period.

The primary interval crosses 2×. Peak process RAM medians were
1800 KiB for shared levels and 1796 KiB for the MLP in both builds.
The four-KiB excess fails the preregistered gate even though the
payload fits. The switch remains much faster at different quality.
This is a synthetic question selector, not an end-to-end teacher
comparison. No H2 conclusion. Next test whether the same benefit
survives a complete acquisition and downstream workload with a
smaller neural precision control.

Use an x86 CPU supporting POPCNT. Same single-request R514 workload,
GCC 14.2, 21 blocks 51501–51521, six shuffled processes each.
Jobs 0–2 follow R514 for the word build and 3–5 repeat them for
the byte scan. Rank intervals describe repeated block variation.
The audit checks archived packed values, ratios, checksums and peaks.

    g++ -O3 -std=c++17 -Wall -Wextra -Werror -mpopcnt -DR514 scripts/r510.cpp -o /tmp/scan515
    g++ -O3 -std=c++17 -Wall -Wextra -Werror -mpopcnt -DR514 -DR515 scripts/r510.cpp -o /tmp/word515
    python scripts/r514.py /tmp/new515 /tmp/word515 /tmp/scan515
    python -S scripts/audit_r515.py
