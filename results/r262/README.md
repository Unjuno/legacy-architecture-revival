# R262 · Certified selective final search

**Functional PASS and cost PASS.** Prefer selective search for repeated
builds under these fixed assumptions. On 768 fresh synthetic five-state
tasks all 52-answer traces, packed banks and emitted tables matched
full search. Both achieved 99.3072% exact-count accuracy over uniform
length-70 words and 708/768 exact target recoveries.

|Method|Build ms|Setup shared across 768 ms/build|Full setup ms/build|
|---|---:|---:|---:|
|Always rescan|25.320|26.257|744.824|
|Selective|13.484|14.421|732.987|

The shared-setup ratio was 0.549 (paired 97.5% interval 0.528–0.573),
a 45.1% saving. Per-seed ratios were 0.541, 0.566 and 0.539.
A single measured setup cost 719.503 ms. At these means 33 builds
sharing setup suffice for 25% savings. A single build saves only 1.59%.

Of 768 cases, 36 certified all 16 ranks, 662 certified a dominant
winner, and 70 rescanned. The gate averaged 0.820 ms. Ranked lists
differed in 304 cases without changing the bank. All five separate
[R261 challenges](challenge.json) triggered rescanning and matched
the original full outputs, including the one where truncation helped.
The rule preserves behavior, including mistakes.

Next isolate the four final questions (6.032 ms on average). Test
whether their answers can affect the compiled table before skipping
any acquisition, and keep the same cost and output checks.

## What the certificate guarantees

[Protocol and proof](../../research/R262.md) · [runner](../../experiments/faustus_minimal/dfa_reconstruction/r262.py) · [summary](summary.json) · [pairs](runs.jsonl) · [host](meta.json)

At answer 40 the original shortlist's worst loss bounds every omitted
candidate from below. Each new observation can only add mistakes.
The gate reuses the 48-answer losses, adds the last four, and sorts
by the same cumulative counts and stable catalogue order. A strictly
better 16th loss certifies all ranks. Otherwise a unique leader strictly
below the cutoff still certifies the packed bank. The 19:1 likelihood
factor for a one-error lead exceeds the 15 possible opponents. Under
R250's 12-error truncation even 16 times 19 to the power 12 fits signed
64-bit arithmetic. Changing noise, bank width, tie handling or compiler
requires rechecking this argument. This says nothing about whether the
leader is ground truth.

## Reproduction

```sh
python scripts/test_r262.py
bash scripts/replay_r262.sh /tmp/new-r262
```

Run with assertions enabled. Runner 86109d0, preregistration 0572deb.
GCC -O3 AVX2 POPCNT, batch one, pinned CPU with uncontrolled clock,
integer losses, Python and NumPy. Timing stages and one-load accounting
follow [R261](../r261/README.md). The short key now denotes selective
search. Gate time is included in final ranking. Rescan means running
the second catalogue search. The separate fallback flag means using
scalar ranking when that scan's top 1024 could split a relevant tie.
The shared endpoint index is still required. RSS covers the joint
experiment. Research checks are outside construction. Full paths
include input replay, validation and compilation. No serving speed,
teacher transfer, per-arm peak RAM or energy comparison. H1–3 NOT_RUN.
