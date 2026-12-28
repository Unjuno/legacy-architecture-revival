# R407 · A wider candidate set leaves selection headroom

[Registration](../../research/R407.md) · [Environment](meta.json) · [Raw](tasks.jsonl.gz)
· [Independent replay](audit.jsonl) · [Summary](summary.json) · [Training](../r400/fits.json)

Run `bash scripts/replay_r407.sh /tmp/new-r407` from a full checkout.
Collection ef37842. R404 synthetic replay, 40401–3 ×128. The three
R400 M40 fits (39701–3) trained for 40 epochs on 1920 graph-disjoint
tasks from R385/388/389/390/392. No retraining or test selection.

After all 48 replies, C selects the first minimum weighted loss
in the original 1024 bank. Q and L rank rows within one maximum
weight of that minimum by R401 slot scores. Q uses bank marginals.
L feeds those marginals and length weights into a frozen 64-unit
MLP. D applies the same MLP and greedily decodes reachable transitions
and acceptance bits without reranking. D still needs the bank.
All four deploy only an 11-byte table. The separate R404 global
classical solver H recovered 350 languages.

|Policy|Exact /384 by fit|Wins / losses vs C|Long correct /49152|Estimated panel seconds median [range]|
|---|---|---|---|---|
|C|349 each|0 / 0|48752 each|1.200 [1.200,1.204]|
|Q|347 each|2 / 4|48695 each|1.341 [1.333,1.344]|
|L assisted|346,347,346|3 / 6, 3 / 5, 4 / 7|48661,48702,48637|1.361 [1.360,1.363]|
|D direct|346,346,345|3 / 6, 3 / 6, 4 / 8|48642,48588,48568|1.350 [1.343,1.354]|

H06 local **FAIL**. L minus C −0.694 pp [−2.431,0.868] misses
the +1 pp target. L minus Q −0.174 pp [−1.476,1.042] UNCERTAIN.
Central 97.5% paired intervals, 10000 draws within seed over
16-task cohorts after averaging fits. Few changes and a reused
panel limit inference. No independent H1/H2/H3 or teacher claim.

167 tasks had multiple eligible candidates. Gold appeared in 371,
so an ideal selector could repair 22 of C's 35 errors. Even selecting
the best output per task across C,Q,L,D and all fits would recover
only 355 (post hoc union of exact flags). D left the eligible set
10, 9 and 7 times, with zero exact recoveries among those outputs.
Three, one and one D outputs were nonminimal. Keep C for bank-only
use and H when global optimization is required. Test whether ranking
trained on actual within-task alternatives preserves C successes
better than independent slot prediction.

## Accounting and checks

Single Xeon Platinum 8573C core 0, uncontrolled 2300 MHz snapshot,
GCC 14.2 -O3, Python 3.12.14, NumPy 2.3.5, batch one, integer
loss and float64 scoring. Three shuffled repeats per fit. Raw
records contain seed, repeat, policy, table and prediction hex,
build and execution nanoseconds. Independent bank vote expansion,
scalar ranking, constrained decoding, product equivalence and
scalar execution checked 13824 trials including 128 length-70
queries each. No network inference in the execution loop.

Estimated totals add median R404 H calibration, setup, retrieval
and acquisition (0.875 s), one checkpoint load where applicable,
and sums of per-task median build and execution times. Acquisition
is historical. H native timings use different kernels. The R400
training log records 1.214, 1.927 and 1.218 s per M40 fit plus
shared scaling and preparation of 1.360 and 3.947 s across model
variants. One task bears the full fit if unshared, or 3.16–5.02 ms
per task across 384 tasks before shared preparation. No recovery of
offline costs demonstrated. Excludes training corpus generation,
external waits, audit, maintenance, peak memory and energy.
