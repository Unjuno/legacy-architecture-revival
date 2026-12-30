# R599 | Does learning the two-probe policy help?

[Protocol](../../research/R599.md) · [R598](../r598/README.md) · [report](report.json) · [measurements](runs.jsonl)

Synthetic pilot, 22 training and 16 held-out distance signatures. Each of three fits used 2,200 training histograms. Each evaluation used 192 tasks, with 24 history observations and exactly two new self-pair probes per task. Test priors share the training mixture formula but have unseen modal geometry. The graph is a carrier for the R595 executor. No claim about natural language.

| Method | Exact table % | Self-rule % | Median policy µs | Median replay µs | 192 tasks ms |
|---|---:|---:|---:|---:|---:|
| Fixed pair | 74.24 | 91.85 | 119.61 | 11.36 | 38.79 |
| Greedy | 76.46 | 92.22 | 62.23 | 11.38 | 19.09 |
| Vectorized exact | 77.88 | 92.74 | 44.81 | 11.34 | 16.11 |
| Direct | 58.65 | 86.41 | 157.93 | 11.50 | 42.98 |
| Assisted | 77.88 | 92.74 | 206.03 | 11.40 | 53.43 |

**FAIL** for the direct policy. Direct minus greedy was −17.81 points (95% paired interval −21.93 to −13.69). Exact minus greedy was +1.42 points [0.48, 2.37] descriptively. Direct fixed 2,726 and broke 19,142 of 92,160 integer probability units relative to greedy. These are weighted outcomes, not independent samples. Assisted selected exactly the same tree as empirical search on all 576 tasks. Full retraining reproduced every tree, probe path, predicted mask and error count. An initial sklearn positional argument error stopped before any measurements. The keyword fix preserved the protocol.

For each of 80 trees the four leaves partition the 32 masks. Selecting the most frequent compatible mask at each leaf maximizes empirical success. Summing four maxima is sufficient to rank candidates. Vectorized search gathers all counts using a precomputed index. Audit independently recomputes its choices with R598 scalar enumeration. Direct predicts 80 population success scores from 32 histogram counts in one pass and decodes one tree. Assisted runs a shared scorer on sorted leaf maxima for all trees. Both use counts divided by six, synthetic population labels and a 32-unit tanh hidden layer. The network supplies only the query policy. Leaf filling and downstream rule compilation stay classical. Matching choices do not establish general equivalence. The direct failure could reflect sample size or missing symmetry, not an impossibility result.

## Cost boundaries

Last column sums one policy construction per task plus one probability-weighted replay per task, averaged over seeds. Replay includes simulated probe access, rule construction, validation and five decoded self queries. Both neural methods require zero downstream model calls by construction. Common histogram collection, graph preparation, population generation for evaluation and real observation latency excluded. Add 0.942 ms once for the index used by exact and neural methods. Mean shared neural training data generation was 183.15 ms. Direct training added 203.51 ms and assisted training 2,908.28 ms. Charging full preparation to each separately gives about 430.6 ms direct and 3,145.8 ms assisted versus 17.05 ms exact per 192 tasks. With amortization neither neural arm showed a recurring saving. Clock variability, NumPy versus Python loops and library overhead limit timing interpretation. The R598 scalar ranking cannot be transferred to this implementation. No memory, power or H1–H3 claim.

Single pinned CPU, batch one task, integer counts, float64 models. See meta.json for versions, clock snapshot and training rows (data ns, then direct and assisted pairs of ns and epochs). Each raw arm stores tree, policy ns and the R598 mask records. Report columns are exact and bit accuracy, transitions ordered 00, 01, 10, 11 against greedy. Time summaries are unweighted minimum, median and maximum.

Run from repository root with a fresh output directory. Use results/r599 for archived checks.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python scripts/r599.py results/new599
python scripts/r599.py results/new599 check
```

Next isolate representation from search by comparing a symmetry-aware direct policy with an equally vectorized greedy baseline on a fresh split. Retain exact search while this grammar fits in memory.
