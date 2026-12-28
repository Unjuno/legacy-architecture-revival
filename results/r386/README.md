# R386 · Updated evidence restores recoveries without a speed gain

[Registration](../../research/R386.md) · [Raw](tasks.jsonl.gz) ·
[Workers](meta.json) · [Audit](audit.json) · [Intervals](summary.json)

Run `bash scripts/replay_r386.sh /tmp/new-r386` with a full checkout.
Collection 4505b92. R385 synthetic replay, seeds 38501–3, 128 tasks
each. Same 42 initial replies and full verified final bound. B keeps
the entire bank, S uses its first 128 rows (R385 H), H ranks by
updated weighted loss then bank index and caps positive votes at 128.
Incomplete scores above the vote window have zero mass and cannot
displace positive rows. Selection time includes the partial sort.

|Second round|Exact /384|Correct /49152|Selection ms|Build ms|Total s|
|---|---:|---:|---:|---:|---:|
|B full|353|48693|413.4|1296.4|2.431|
|S original prefix|344|48569|386.4|1226.4|2.329|
|H updated|354|48702|418.3|1288.6|2.429|

H changed 228 traces versus S, gained 13 exact recoveries and lost
three (368 unchanged). Versus B only 42 tasks had more than 128
positive rows, 16 changed questions and one gained exact recovery.
Full first-round work and second-round rescoring remain. Retain B.
No evidence here that a learned ranker would save time.

## Paired central 98.4% intervals

* H minus S exact +2.60 pp [0.78, 4.43], UNCERTAIN at +1 pp.
* H minus B exact +0.26 pp [0, 1.04], PASS at −1 pp.
* H time savings versus B 0.07% [−2.58, 2.41], FAIL at 10%.

Only one discordant H/B exact outcome makes the bootstrap fragile.
The quality pass describes this reused panel. Test early ranking
on independent graphs before drawing generalization conclusions.

The audit fully scores 1024 rows and reconstructs H's last six
questions for every task. It checks scalar responses, product
equivalence, long words and repeat consistency. B and S reproduce
R385 B and H during collection. No independent optimality proof.
Linux Xeon Platinum 8573C, CPU 0, uncontrolled 2300 MHz snapshot,
GCC 14.2 -O3 AVX2 POPCNT, integer DFA and double mass conversion.
One thread, batch one, three randomized repeats, 27 processes.
Totals sum task medians plus one median setup per seed. Stage
medians need not add. Includes simulated replies through 128
length-70 predictions. Excludes calibration, fixtures, transport,
compilation and audit. Worker peaks and repeat ranges in summary.
Energy, external response latency and neural comparisons unmeasured.
