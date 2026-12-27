# R341 · Delayed answers and exact recovery

[Protocol](../../research/R341.md) · [Environment](meta.json) ·
[Compressed traces and banks](tasks.jsonl.gz) · [Summary](summary.json) ·
[Post hoc failure audit](errors.json)

Run `bash scripts/replay_r341.sh /tmp/fresh-r341` from the repository
root with R340 prerequisites and archives, Python, NumPy, SciPy,
scikit-learn and GCC on AVX2/POPCNT Linux. The runner records the
checkout revision. Original collection used a34fdf0. The independent
policy audit recomputes votes on the supplied banks, product languages
and every long prediction. It does not independently rebuild the index.

On 6144 new synthetic minimal five-state machines, D chooses each of
12 follow-ups after seeing all earlier answers. Q chooses three groups
of four. Both start with the same 36 noisy answers and 1024 candidates.
All 48 observations have 5% flip probability coupled by position.
Both deploy only an 11-byte table. No training or generator calls.

Policy | Exact by seed 34101–3 | Exact % | Long word % | Local ms | Delayed ms
---|---|---:|---:|---:|---:
D | 1828 / 1798 / 1814 | 88.54 | 98.75 | 6.06 | 77.85
Q | 1792 / 1786 / 1780 | 87.21 | 98.66 | 7.16 | 29.39

H09 restricted **UNCERTAIN**. Q gained 88, lost 170 and left 5886
unchanged. Its exact difference was −1.335 points (paired 97.5%
interval −1.937 to −0.765). The interval excludes zero but straddles
the registered −1 point margin. Long-word accuracy obscures these
differences because a wrong language can agree on most sampled words.

On the first 64 tasks per seed, 5 ms sleeps per round produced a
mean time ratio Q/D of 0.378 (0.358–0.401), or 2.65× speedup.
Actual mean waits were 22.12 and 71.55 ms, respectively. Local Q
was slower. Timing includes prefix replies and retrieval, follow-up
selection and replies, checked table construction, 128 serial length-70
queries and one index setup per 2048 tasks. Delayed arms ran separate
prefix scans. Local arms share the prefix and each pays its cost.
One pinned core, unmanaged clock, single task, one observation per
policy per condition, GCC -O3 AVX2 integer scorer, Python scalar
executor. Raw ns. Excludes harness bookkeeping, imports, compilation,
fixtures, test scoring and storage. Synthetic delay assumes parallel
answers, with no network or bandwidth measurement. No power, peak RAM,
teacher comparison, historical attribution or H1–3 decision.

Post hoc, the target was absent in the same 184 cases. It tied for
best but lost stable selection in 201 D and 263 Q cases. It scored
strictly worse in 319 D and 339 Q cases. Thus 62 of the net 82 extra
errors fall in the tie category by marginal counts. This cannot tell
us which individual errors a different tie policy would fix. In
errors.json, unique counts failures with a present target and a
unique wrong winner, a subset of beaten. Retain D locally and test
reserving the last question for a tie split on fresh graphs, against
uniform smaller batches at the same round budget.

[Exploratory tie interventions](ties.json) hold the bank and all
answers fixed. There were 629 ties for Q versus 492 for D. Taking
the last minimum instead of the first gained 155 and lost 134 for
Q, but gained 87 and lost 98 for D. Uniform selection would give
5364.22 Q and 5437.50 D in expectation. An omniscient choice among
minima would reach 5621 and 5641 respectively, for diagnosis only.
Reverse Q versus original D falls just 61/6144 (0.993 points)
short. This post hoc point estimate cannot rescue the registered
comparison. A new sample is needed before preferring that ordering.
Independent replay passed 12288 policies and products and 1572864 labels.
