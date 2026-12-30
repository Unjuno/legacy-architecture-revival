# R521 · Separate the executor gain from the selector gain

**FAIL for a twofold advantage of the integer selector.**
[Plan](../../research/R521.md) 6f1e1447 · [runner](../../scripts/r521.py)
1eb83824 · [host](meta.json) · [raw](blocks.jsonl) · [report](report.json)

|Route|Full time ns|Peak KiB|
|---|---:|---:|
|Vector binary32 MLP, direct candidate scoring|4804|3088|
|Vector binary32 MLP, vector tables|2299|3092|
|Integer levels, vector tables|1969|3096|

Across matched blocks, changing only the selector gives 1.172×
(1.065–1.296). The secondary executor contrast with the same MLP
gives 2.123× (1.892–2.449). The latter median exceeds two, but its
lower bound does not and peak RAM increased by a page. No project
gate is met. The larger gain comes from changing how the acquired
rule is used. The levels selector costs 2595–2730 bytes including
its coefficient aid versus 1412 bytes for the binary32 MLP.

For eight uses, prefer compiling the acquired rule if latency matters.
The vector MLP remains useful for minimizing selector payload.
The R509 switch has different quality and is covered in R519–520.
A next falsification is to vary candidate width beyond the byte
domain before recommending this representation more broadly.

## Replay

The neural control calculates four hidden units in parallel, keeping
each input accumulation and final output reduction in R516 order.
All 16632 score bins matched before benchmarking. All warmup output
bytes matched the R517 tuple reference. Timed sums also matched.
Each route includes acquisition, eight-byte rule construction,
any table conversion and execution over eight candidate groups.
Measurements exclude offline fitting, input generation and I/O.
Same hardware, workload and R519 conventions except 41 blocks and
SSSE3 throughout. The three jobs are direct, table and levels in
row order. Ratio arrays contain min, ranks 14, 21, 28 and max.
Nominal median coverage is 97.25% under independent continuous
blocks. Wide extrema suggest host variability. This is conditional
on clean simulated answers and the R509 graphs. No semantic teacher
or new quality inference.

    bash scripts/build_r521.sh /tmp/b521
    python -S scripts/r521.py /tmp/new521 /tmp/b521
    python -S scripts/check_r521.py /tmp/new521
