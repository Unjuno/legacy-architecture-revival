# R296 · Additional questions nearly exhaust the fixed ties

**H02, H06 and H10 UNCERTAIN.** At four new answers, targeted
questions recovered 40 more languages on L and 35 more on E than
uniform questions. Neither cleared +5 pp in all three 99% block
intervals. L minus E with targeted questions gained 15/384 (+3.91 pp).
The selection algorithm is classical throughout. The learned prior
enters upstream through L.

|R294 pool and policy|Exact at 0/1/4/8 answers|Word % at 4|Mean incremental µs at 4|
|---|---|---:|---:|
|E empirical, random R|138/141/149/158|89.70|452.18|
|E empirical, targeted D|138/163/184/191|91.16|712.87|
|L learned, random R|146/149/159/167|90.53|411.88|
|L learned, targeted D|146/173/199/204|91.70|690.70|

On L, D versus R fixed 44 and broke four at four answers.
On E it fixed 36 and broke one. D computes all 511 query columns
for nonsingletons. Random scoring evaluates only selected words.
Both ask even on singletons. No equal-time or deployment claim.

## Post hoc finite-pool limit

After primary scoring, [oracle.json](oracle.json) records task key,
exact target membership and highest correct count among the tied
tables using all 128 test labels. This deliberately privileged analysis
is diagnostic only. The choice of one fixed table per task cannot
exceed the per-task maximum on these same words. E contains 198 exact
targets with a word ceiling of 92.34%. L contains 213 with a ceiling
of 93.02%. Eight targeted answers recovered 204 of those 213 on L.
Even unlimited extra questions cannot reach 95% on this sample while
restricted to one of these tables. This bound excludes ensembles,
table revision and new tasks. Next reopen candidates one error above
the initial minimum under identical answer budgets. Test whether
coverage gains survive increased ambiguity before further timing work.

## Reproduction

Run `bash scripts/replay_r296.sh /tmp/new296` in the R295 environment.
See [protocol](../../research/R296.md), meta.json and the archived
[R295 ties](../r295/tasks.jsonl). Original training and initial 40
observations were reused. Single pinned Linux thread, uncontrolled
clock, batch one, uint8 states, native integer counts. Raw phase times
are ns. Summary phases in µs are setup including pool decoding, question
choice, synthetic oracle and loss update with validation. Zero-based
indices refer to R295 table order. Changes count wins, losses and ties.
Timing excludes initial pool construction, logging and evaluation.
No peak RAM, energy or H1–3 measurement.

Independent scalar replay matched all 12288 questions, noisy answers
and selections plus 4608 evaluation vectors. This is exploratory reuse
of known synthetic tasks. Intervals condition on initial fits and pools.
