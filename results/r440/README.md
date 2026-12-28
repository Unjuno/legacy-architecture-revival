# R440 · Retention on both sides changes the amortization result

[Registration](../../research/R440.md) 27a0f80 · Worker 7cfa7fe
· Analysis b9dcf18 · [Host](meta.json) · [Runs](runs.jsonl)
· [All prefixes](summary.json)

**Primary H09 local FAIL for T and B.** R439's two-session projection
assumed the quantized cache was discarded. That advantage reappears
against reset control C. Against retained L, neither learned method
saved the registered 5% in any primary block. T remained fastest on
CPU alone. A preexisting tree can still be useful if extra observations
are cheap or memory is tight.

## Cumulative avoidable cost after two sessions in ms

|Seed|C reset|L retained|T direct|B hybrid|T saving vs C|T saving vs L|B saving vs L|
|---|---:|---:|---:|---:|---:|---:|---:|
|44001|313.7|215.2|207.0|210.8|34.02%|3.82%|2.05%|
|44002|321.3|213.7|217.7|220.4|32.23%|−1.89%|−3.13%|
|44003|305.3|206.2|208.6|204.7|31.65%|−1.16%|0.75%|

Each session has 20000 new continuous requests. R438 L pays for
9245–9273 DP solves initially, 2791–2852 next and 1516–1559 in
session four. C solves 9191–9321 in session two. Both emit identical
schedules. The low early-rate fallback in L still requires fresh DP.
T uses one R419 CART traversal per request. B substitutes exact DP
through 3% early rate. Of 120000 observations of schedule quality
across the first two sessions, 2040 T and 1553 B exceeded 1%
relative expected excess, versus zero L. All met the mean criterion.

By four sessions T took 116.6–131.7 ms CPU including training vs
272.1–280.7 ms L. At the assumed serial price of 80 µs per expected
probe equivalent above optimum, L saved 12.98–14.38% of avoidable
cost vs T. Restoring common expected observations reduces that to
0.029–0.033% of modeled total. Post hoc, dividing the CPU difference
by T's extra expected equivalents over L puts fourth-prefix parity
at 60.06–62.75 µs. No external service latency was measured.

## Reproduction and verification

Run `bash scripts/replay_r440.sh /tmp/new-r440` with R439 dependencies.
PCG64 seeds 44001–3 paired with frozen fits 41911–3. Generate all
80000 triples per seed under the broad R439 law before drawing
independent Bernoulli tapes. NPZ fields include grid, packed tape,
original and projected optimal costs, schedules A (exact reference),
L and T, plus traces L0–3, T0–3 and B0–3. C traces equal L.
Raw rows give seed, pass, arm, zero-based session, setup ns,
online ns including final release, and solve count.

Five shuffled trajectories with fresh state per pass. Medians of
cumulative wall times. R419 labeling, fit and packing charged once
where applicable. Warm text load, setup, validation, one fixed
execution per request and state release included. One Xeon 8573C
core 0, uncontrolled 2300 MHz snapshot, GCC 14.2 -O3 -mavx2,
scalar requests, double DP. Shared buffers, audit, process start,
peak RSS and energy excluded. Correlated prefixes and three paired
blocks support descriptive ranges only. No H1/H2/H3 verdict.

The [same-host repeat](repeat_summary.json) gave UNCERTAIN for
both gates. T saved −0.79% to 10.66% vs L at two sessions and B
saved −2.60% to 7.65%. Two blocks cleared the margin. L still
won on avoidable cost after four sessions in all blocks. Avoid
a universal two-session threshold. Next vary the distribution
between sessions to test the dependence on retained key overlap.

A preliminary report invocation before the collector closed its
log stopped at the required row count. After collection all 240
rows passed. Each collection checked 4800000 timed outputs against
untimed references. Independent tree traversal, original and
projected Bellman checks, occupancy differences and trace prefix
sums passed. All archived arrays matched across collections.
