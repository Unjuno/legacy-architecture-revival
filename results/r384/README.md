# R384 · Smaller question banks change what can be recovered

[Registration](../../research/R384.md) · [Raw trials](tasks.jsonl.gz)
· [Environment](meta.json) · [Audit](audit.json) · [Intervals](summary.json)

Run `bash scripts/replay_r384.sh /tmp/new-r384` with a full checkout.
Collection 709d50e, R381 synthetic reuse, Xeon Platinum 8573C CPU 0,
2300 MHz snapshot without frequency control, GCC 14.2 -O3 AVX2 POPCNT,
one thread, one task at a time. Integer DFA operations and double
exponential mass conversion. Three randomized repeats per seed, 27
fresh processes. R383 B retrieval and final bound always see 1024
candidates. Only the two batches of six questions use the shorter
prefix. All arms have 48 observations on the same noise streams.

|Rows|Exact /384|Correct /49152|Gains / losses / unchanged vs B|Selection s|Build s|Native s|
|---|---:|---:|---:|---:|---:|---:|
|1024 B|352|48763|0 / 0 / 384|0.412|1.232|2.395|
|128 H|339|48550|4 / 17 / 363|0.099|1.313|2.147|
|64 S exploratory|333|48447|7 / 26 / 351|0.061|1.444|2.231|

H changed 266 traces. S changed 303. Search visits rose from
1,768,812 to 1,859,263 and 2,052,244 respectively. The extra build
work at 64 outweighed the additional selection savings versus 128.
Timing sums per-task medians plus median setup per seed. Independent
stage medians need not add. Includes simulated responses through 128
length-70 predictions per task. Excludes compilation, calibration,
fixture generation, transport, controller and verification of results.
Bound checking is included. See summary for replicate totals, task
ranges and worker peaks. Energy and real response delays unmeasured.

## H versus B, central 98.4% paired intervals

* Exact difference −3.39 pp [−6.25, −1.04], FAIL.
* Word difference −0.43 pp [−0.9725, +0.0468], PASS.
* Time saving 10.34% [4.68, 15.81], UNCERTAIN.

Both accuracy bounds lie close to the −1 pp margin. The bootstrap
uses 24 cohorts within three seeds. Discrete tails, host noise and
reuse warrant independent replication. Retain B for exact recovery.
A next test could preserve the full first batch and narrow only after
six new observations have reduced ambiguity.

The scalar audit regenerates noisy answers and long words, checks
language equality via reachable state pairs, rescans all candidate
losses and checks repeat consistency. Full B matched R381 during
collection. For narrower arms it checks returned loss and feasibility
against the bank, without independently proving global optimality.
No neural comparison or new H2/H3 claim.
