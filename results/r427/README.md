# R427 · Exact prefix payback depends on retention

[Registration](../../research/R427.md) 885ded6 · Collection 1254d90
· [Host](meta.json) · [Raw timings](runs.jsonl) · [Summary](summary.json)

Run `bash scripts/replay_r427.sh /tmp/new-r427` with R425 dependencies
including scikit-learn 1.8.0. Three synthetic trajectories each pair
one R419 fit (41911–3) with a workload seed (42701–3). Each session
draws 10000 distinct specs outside training, shuffles two copies
and generates fresh R425 observations. Specs can recur across
sessions. Five shuffled passes with persistence reset between passes.

## Cumulative CPU wall time through session eight in ms

|Seed|C reset|P persistent|E eager|T tree|First sustained E lead vs C|E saving vs P|
|---|---:|---:|---:|---:|---:|---:|
|42701|272.04|226.93|210.12|170.35|4|7.41%|
|42702|286.43|216.48|218.07|171.13|4|−0.73%|
|42703|264.49|201.53|206.35|148.37|5|−2.39%|

**Local H09 PASS vs C and UNCERTAIN vs P.** E paid for all 3060
prefix rows upfront. It saved 21.98–23.87% vs C, which computed
6816–6895 rows across sessions. P computed only 2679–2707 rows
but rewrote the 483480-byte cache after dirty sessions. Only one
block cleared 5% savings over P. At the first session E lost to
both alternatives in every block. The lead refers only to observed
prefixes through eight sessions.

All three hybrids emit identical schedules. T uses pure CART and
wins CPU time while consuming more expected observations. With
R425's assumed serial price of 80 µs per extra probe equivalent,
eight-session avoidable costs were 438–452 ms for E, 433–459 ms
for P and 552–577 ms for T. These include expected excess over the
common exact baseline, not measured external delays.

## Repeat and checks

The [same-host repeat](repeat_summary.json) passed vs C (23.91–25.51%
saving) and failed vs P (−0.67% to 0.67%). All inputs and traces
matched the primary archives. The repeat does not replace the original
decision. Prefer persistent lazy filling when reuse is unknown.
Next isolate whether the persistence advantage survives with a fully
classical persistent lazy table covering all rates, removing tree costs.

Raw rows give seed, pass, arm, zero-based session, prefix creation
including write, setup, online, dirty write (times in ns) and miss
count. Each prefix uses the median of cumulative trajectory times
including one R419 labeling, training and packing charge and local
tree conversion/write. Fresh vectors, warm files, close without
durability sync. Execution includes one fixed-executor traversal per
request. Scalar requests, GCC 14.2 -O3 -mavx2, double DP, core 0 of
Xeon 8573C, uncontrolled 2300 MHz snapshot. Shared input production,
audit, process startup, cold storage, peak RAM and energy excluded.

Each collection checked 9600000 schedules against R420 references.
NPZ stores session IDs, flattened request tapes packed high bit
first and H/T traces (probes, rounds, decision). Python reconstructed
every stop from prefix counts and audited miss counts against set
differences. Ranges describe three coupled blocks, no population
interval or claim about unobserved horizons. No H1/H2/H3 verdict.
