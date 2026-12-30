# R258 · Conditional aggregation failed the local speed gate

[Protocol](../../research/R258.md) · [data](runs.jsonl) · [summary](summary.json)

The mean refresh increased from 34.061 to 95.888 ms, a baseline/candidate
ratio of 0.355 (paired task bootstrap 95% interval 0.348–0.363). FAIL.
All 240 paired ordered top-256 pools matched the archived scalar-audited
R257 bytes. All 60 early replays matched every non-timing field including
four noisy answers, final rankings, compiled tables and exact counts.
The separate candidate path averaged 139.682 ms including questions and
final construction, excluding common setup, the first 48 observations
and audit-only checks. No matched full-path speed claim.

For each topology the all-reject loss plus each negative per-state
change minimizes additive loss over unrestricted masks. Restricting to
valid masks cannot reduce this minimum. At equality every later graph
loses the catalogue tie, so skipping it preserves order. Loss packs
48-answer errors times 64 plus 40-answer errors, in integer units.
There are at most 3112 weighted error units. All-reject and all-accept
repeated queries were checked against the old implementation, and bad
indices and labels rejected.

This bound still requires endpoint accumulation. The conditional kernel
checks five states per endpoint and GCC reported missed vectorization
([diagnostic](vectorization.txt), compile with replay flags and
`-fopt-info-vec-all -c` instead of linking). Those observations motivate
[R259](../r259/README.md). They do not isolate the cost of pruning.

Run `bash scripts/replay_r258.sh /tmp/new-r258`. Code dee8986 includes
a post-launch Python refactor to select the candidate symbol and simplify
one edge check. The C++ kernel and timed loop are unchanged. Single pinned
CPU, uncontrolled clock, batch one, GCC -O3 AVX2 POPCNT, integer kernels.
See meta.json for versions and index setup. Each ns pair is baseline then
candidate, first gives execution order by index. No teacher, new training,
energy or peak memory measurement. H1/H2/H3 NOT_RUN.
