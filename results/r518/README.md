# R518 · Isolate the remaining cost of question choice

**PASS for limited leverage at eight uses.** [Plan](../../research/R518.md)
29b6567e · [driver](../../scripts/r518.py) eb704665 ·
[blocks](blocks.jsonl) · [ratios](report.json) · [host](meta.json)

Supplying the exact recorded MLP question by index gave a median
paired binary32/lookup ratio of 2.981 (2.594–3.348) for one group
but only 1.481 (1.401–1.553) for eight. This indicates substantial
cost outside selection when reusing rules. It does not prove an
algorithmic speed ceiling. Lookup needs one precomputed answer per
graph and size, assumes the case ID is known and excludes provision
cost. Never use this diagnostic as a deployable control.

R517 input generation, platform, checks and ratio conventions apply.
Both arms carry the same 4096 question bytes. Arm 0 computes the
selection from observations, arm 4 reads the answer. The preset
question reveals no extra comparison answer. Both ask it, rebuild
and serve the same rule. Next compare faster candidate evaluation
in every arm before attributing any system improvement to the selector.

    g++ -O3 -ffp-contract=off -mpopcnt -std=c++17 -Wall -Wextra -Werror -DR516 -DR518 scripts/r517.cpp -o /tmp/r518
    python -S scripts/r518.py /tmp/new518 /tmp/r518
    python -S scripts/audit_r518.py

The last command independently checks archived R516–518 ranks,
parameters, rule bytes, output sums, medians and ratios.
