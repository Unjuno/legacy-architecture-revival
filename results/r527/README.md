# R527 · A stronger eight-field comparator

**FAIL for twofold speed at eight uses.** All 253952 reference
indices passed independent replay, including ties. FAIL denotes
the statistical decision. [Plan](../../research/R527.md) c11933e6 ·
[driver](../../scripts/r527.py) 44c12a4d · [host](meta.json) ·
[raw](blocks.jsonl) · [reference](winners.bin) · [summary](report.json).

|Input|Uses|Direct vector table time / mask time, median (ranks 9–23)|
|---|---:|---:|
|Independent|8|1.012 (0.970–1.048)|
|Shared upper half|8|0.600 (0.527–0.785)|
|Independent|1|2.210 (2.065–2.276)|
|Shared upper half|1|1.558 (1.488–1.625)|

Only the first row was gated. A single use pays the full table
construction cost. Reuse and delayed elimination favor tables.
The independent eight-use range was 0.090–6.124, so individual
timings are noisy. No blocks excluded. The R523 eight-field 2.25×
observation depended on its comparator. R526 isolates this cost
on matched tasks. Wider scalar comparisons remain separate.

[R523](../r523/README.md) layout and flags plus R527. Each of 31
processes uses 128 fresh tasks per width, four timed passes,
single thread, batch one, integer candidates and supplied rules.
Clock uncontrolled. Model calls zero. No evidence here on costs
of learning or extracting rules. Next test the single-use effect
with full acquisition and a lightweight selector.

    g++ -O3 -std=c++17 -mssse3 -mavx512f -mavx512bw -Wall -Wextra -Werror -DR523 -DR527 scripts/r522.cpp -o /tmp/r527
    python -S scripts/r527.py /tmp/new527 /tmp/r527
    python -S scripts/audit_r523.py 527
