# R356 · Changing one search initializer

[Protocol](../../research/R356.md) · [Raw logs and candidates](tasks.jsonl.gz)
· [Host and loading](meta.json) · [Contrasts](summary.json)
· [Exploratory distance](distance.json)

Run `bash scripts/replay_r356.sh /tmp/new-r356` on a full checkout
with predecessor archives, Linux AVX2/POPCNT, G++, Python, NumPy,
SciPy and scikit-learn. Collection commit 3f021be. One pinned CPU,
2300 MHz snapshot, uncontrolled frequency, single BLAS/OpenMP thread.
Synthetic binary minimal five-state targets, no natural language input.
The R350 supplier uses 36 initial answers followed by 12 adaptive
questions. R352 calibration uses 64 simulated flips per length per
16 graphs. Noise is 1% through length six, then 9% through eight.

U draws four constrained random transition graphs. S and T substitute
R355 float32 slot predictions from 20 and 200 epochs respectively for
the first graph. J substitutes the graph of B, the weighted winner
from the shared 1024 candidates. K uses four different bank graphs
ranked by unweighted loss. K changes all four lanes. B skips search.
Search scores 1312 proposals per task, refitting acceptance masks by
majority vote with ties rejecting. Eight rounds retain four unvisited
graphs per frontier. Final selection keeps the first minimum error.
Coverage requires an equivalent machine among evaluated proposals.
Each deployed table is 11 bytes. A scalar integer loop answers 128
length-70 queries without calling a generator.

Each total charges setup once, calibration per cohort, question
acquisition including bank retrieval, construction and execution.
S and T add checkpoint loading and historical R354 corpus and R355
fit times. For reuse subtract prior_data_fit_ns. Per-task local
distributions omit calibration, setup and offline work. Build timing
adds B selection to J and B only. Excludes compiler, archive I/O,
interpreter startup, reference labels, unused diagnostics and audits.
No power, peak RAM, teacher parity or hardware-independent speed claim.

The audit verifies answers, bank reranking, matched starts, search
moves, product equivalence and predictions. It trusts initial retrieval,
random draws and question choice. Exploratory distance is the minimum
mismatching destinations over all 24 relabelings fixing the start.
It ignores masks. Distance strata condition on outcomes of initialization
and cannot identify causal mediation.

|Start or scorer|Covered|Exact / 768|Word %|Total s|
|---|---:|---:|---:|---:|
|U random|306|286|86.73|18.225|
|S short fit|341|325|88.05|37.718|
|T long fit|333|312|87.64|77.982|
|J weighted winner|749|704|99.18|18.206|
|K four bank graphs|751|695|98.91|19.953|
|B weighted selection only|—|702|99.18|6.522|

Exact recovery differences in percentage points with 99% intervals:

- S−U +5.08 [1.43, 8.85], PASS. 111 gains, 72 losses, 585 unchanged.
- T−U +3.39 [−0.65, 7.29], UNCERTAIN.
- S−J −49.35 [−53.78, −45.05], FAIL.
- T−J −51.04 [−55.47, −46.48], FAIL.
- T−S −1.69 [−6.12, 2.86], UNCERTAIN.

The short fit helped against random initialization at nearly identical
mean distinct counts (1084.34 vs 1084.37). Its first graph was closer
than U on 376 tasks with net +51 recoveries there, net −12 elsewhere.
Mean distances were 5.50 for U, 5.05 for S and 0.21 for J. A useful
partial prediction therefore had little practical value given retrieval.
Even excluding historical fits, S used 18.185 online seconds vs B's
6.325. J recovered two extra languages in aggregate over B at 2.79
times total cost. That small contrast was descriptive only.

All 768 bank winners, 3840 searches, 4608 products and 589824 labels
passed replay. Retain B. Next freeze J proposals and replace only
final unweighted selection with calibrated likelihood, including B
as a fallback. Can selection reclaim any of the 45 covered misses
without losing already correct answers? H1–H3 remain open.
