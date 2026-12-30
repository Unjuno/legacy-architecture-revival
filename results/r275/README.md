# R275 · Native question scoring reduces full build time

**Preservation PASS, 20% savings UNCERTAIN.** On all 1,536 archived
R273 tasks the paired builds reproduced question traces, final lists,
losses, packed banks and emitted tables. Mean time fell 21.13%.
The paired 97.5% interval supports a reduction of 19.20–22.87%,
straddling the threshold. [Protocol 86bbd3c](../../research/R275.md)
· [raw](runs.jsonl) · [summary](summary.json) · [host](meta.json).

|Path|Mean build ms|Median ms|Initial acquisition ms|One-load ms|
|---|---:|---:|---:|---:|
|Reference|10.392|8.987|9.545|715.848|
|Native tail|8.195|6.595|7.303|714.573|

Build times include setup divided over 1,536 builds. One-load
estimates charge full index initialization and any extra library load.
Native/reference ratios were 0.792, 0.789 and 0.785 across seeds.
The ratio was 0.762 when the reference ran first and 0.818 in reverse.
Different tasks contribute to these strata. Next repeat both orders
within task on fresh data to separate cache effects from case mix.
Do not infer a serving speedup or architecture advantage from this
implementation change. H1/H2/H3 NOT_RUN.

The native implementation uses R186 expansion once per candidate
and signed 128-bit integer margins across 256 candidates and 511
possible questions. The earliest minimum wins. The same R263 stopping
callback runs before each probe. An initial loss spread above 23
triggers Python replay before the first answer. Otherwise at most
three updates precede scoring and the absolute sum is bounded by
256 × 19^26, within signed range. No fallback occurred in this cohort.

Run `bash scripts/replay_r275.sh /tmp/new-r275` with assertions enabled.
Runner 204aef2. GCC -O3 AVX2 POPCNT, one pinned CPU, batch one,
uncontrolled clock, two builds per task, 20,000 stratified paired
draws. Wrapper installation and archived checks outside the timer.
30 synthetic paired boundary cases, constant-vote tie handling and
three invalid-input checks passed. Both R274 and R275 summaries
reproduced byte for byte. Energy and per-arm memory unmeasured.
