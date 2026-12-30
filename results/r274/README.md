# R274 · Two stages account for 68.5% of full build time

[Protocol 346f22b](../../research/R274.md) · [raw](runs.jsonl) ·
[summary](summary.json) · [host](meta.json).

**Scan share PASS.** The initial catalogue scan took 33.20% (paired
95% interval 32.19–34.24%). The R254 tail after answer 48 was slightly
larger at 35.34%. No significance test ranks those two stages.

|Instrumented stage|Mean ms|Fraction of total|
|---|---:|---:|
|First 40-answer catalogue scan|3.552|33.20%|
|Two native four-question rounds B and A|0.370|3.45%|
|Adaptive tail on 256 candidates|3.781|35.34%|
|R262 selection gate|0.469|4.39%|
|Full refresh on 164 tasks, averaged over all|1.277|11.94%|
|Conditional additional identification|0.191|1.78%|
|R250 compiler|0.201|1.87%|
|Index setup /1536|0.394|3.69%|

Other time covers sorting, validation, initial simulated responses and
wrapper overhead. Gate is its internal clock, rescan includes residual
ranking overhead when invoked. The summary has the complete partition.
Plain builds averaged 10.648 ms versus 10.698 ms instrumented (+0.48%).
Both preserved the archived evidence, banks and tables throughout.
The tail averaged 0.018 ms when no question was needed, 2.739 ms
for one and 5.083 ms for four. Next test grouped native scoring of
the same questions before changing the index. A time share alone
does not establish attainable speedup.

Run `bash scripts/replay_r274.sh /tmp/new-r274` with assertions enabled.
Runner 93037e6. Same R273 pinned CPU protocol, uncontrolled clock,
integer scoring, GCC -O3 AVX2 POPCNT, one task per build. Two builds
per archived task, alternating order. No new tasks, serving, energy
or memory claims. H1/H2/H3 NOT_RUN.
