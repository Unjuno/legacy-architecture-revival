# R520 · Vector tables for larger groups

**UNCERTAIN for a further 20% time reduction.** [Plan](../../research/R520.md)
20c948e9 · [implementation](../../scripts/nibbles_r519.hpp) a50e725c ·
[blocks](blocks.jsonl) · [report](report.json) · [host](meta.json)

At eight uses the paired scalar/vector table time ratio with the
binary32 selector was 1.404 (1.061–1.538). Median full acquisition
time fell from 2363 to 1729 ns and median process peak moved from
3088 to 3092 KiB. The lower bound misses the 1.25 speed threshold.
Levels and switch ratios were 1.465 and 1.459. With vector tables
on both sides, binary32/levels was 1.286 (1.136–1.417). This is
still below 2×. Do not chain speed ratios across separate runs.

R519 conversion is shared. For sizes 16, 32, 64 and 128, SSSE3
selects the two component scores for sixteen candidates at once.
Compute the maximum by unsigned byte reduction and locate the
first matching index. Smaller groups retain scalar lookup. This
implementation assumes the registered sizes. It uses up to eight
temporary score vectors. All scores and winners matched the R519
references. Same measurement and record format as R519, except
mode 0 is scalar lookup and 1 enables vector lookup. Both executables
target SSSE3. See R521 for a vectorized neural baseline.

    g++ -O3 -ffp-contract=off -mpopcnt -mssse3 -std=c++17 -Wall -Wextra -Werror -DR516 -DR519 scripts/r517.cpp -o /tmp/r520-scalar
    g++ -O3 -ffp-contract=off -mpopcnt -mssse3 -std=c++17 -Wall -Wextra -Werror -DR516 -DR519 -DR520 scripts/r517.cpp -o /tmp/r520-vector
    python -S scripts/r520.py /tmp/new520 /tmp/r520-scalar /tmp/r520-vector
    python -S scripts/audit_r520.py 520
